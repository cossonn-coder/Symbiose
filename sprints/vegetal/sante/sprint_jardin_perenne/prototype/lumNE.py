import sys; sys.path.insert(0,'.')
from tools.simserver.server import SimServer
s=SimServer(); s.cmd_init({"config":"full","seed":42})
for _ in range(6): s.cmd_step_week({})
g=s.engine.game_state
t=next(t for t in g["tiles"] if t.tile_id=="NE"); e=g["eco"]["NE"]
print("NE été : lumière | humidité (lame=*)")
for r in range(e.rows): print(r,' '.join(f"{e.lumiere.at_plot(r,c):.2f}" for c in range(e.cols)),'|',' '.join(f"{e.humidite.at_plot(r,c):.1f}"+('*' if e.eau_surface.at_plot(r,c)>.1 else ' ') for c in range(e.cols)))
for p in t.plants: print(p.plant_class.name,p.position,round(p.plant_class.canopy_radius_at(p)),round(e.lumiere.light_received(p),2))
