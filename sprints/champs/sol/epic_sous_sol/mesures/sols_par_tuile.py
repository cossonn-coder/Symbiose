import sys
from tools.profile_monde import _build_engine_full
g=int(sys.argv[1]); en=_build_engine_full(g)
m=lambda f:sum(map(sum,f.data))/(f.rows*f.cols)
def etat(t0):
    print("graine",g,"semaine",t0)
    for t in en.tiles:
        e=en._eco(t); f=e.epaisseur_sol; v=[x for r in f.data for x in r]
        print(f"  {t.tile_id:3s} {t.soil_type:7s} {e.rows}x{e.cols} hum {m(e.humidite):.2f} pH {m(e.ph):.2f} N {m(e.n):.2f} P {m(e.p):.2f} K {m(e.k):.2f} hum.act {m(e.om_active):.2f} hum.stab {m(e.om_stable):.2f} struct {m(e.structure_sol):.2f} épais {m(f):.1f} cm (max {max(v):.1f}) micro {m(e.microbiome):.2f} myc {m(e.mycelium):.2f}")
etat(0)
for w in range(78): en.tick_semaine()
etat(78)
