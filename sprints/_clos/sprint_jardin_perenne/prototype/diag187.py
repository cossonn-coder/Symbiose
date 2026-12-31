import sys, json, time, pickle
sys.path.insert(0, sys.argv[1])
from collections import defaultdict
from tools.simserver.server import SimServer
from tools.simserver.chronique import _cle
from sim.causes_bilan import affiner
from sim.evenements import evenements
from sim.weather import weather_at
mode, sem, out = sys.argv[2], int(sys.argv[3]), sys.argv[4]
seed = int(sys.argv[5]) if len(sys.argv) > 5 else 42
srv = SimServer(); r = srv.cmd_init({"config": "full", "seed": seed}); assert r.get("ok"), r
if mode == "on":
    r = srv.cmd_automate({"op": "on"}); assert r.get("ok"), r
e = srv.engine; gs = e.game_state
viv = {id(p): (p, t.tile_id) for t in gs["tiles"] for p in t.plants}
fond = {i: dict(esp=_cle(p), tuile=t, pos=p.position, mort=None, h=[]) for i, (p, t) in viv.items()}
morts, levees, tuiles = [], [], defaultdict(list)
def recense(): return {id(p): (p, t.tile_id) for t in gs["tiles"] for p in t.plants if p.is_alive}
ref = dict(viv); cur = recense(); t0 = time.time()
causes_ch = srv.engine
def etat(p):
    return [round(p.reserves,3), round(p.feuillage,3), round(p.bilan_net,3), p.limitant, round(1-p.shade_memory,3),
            round(p.asphyxie_memory,3), round(p.pourriture_memory,3), round(p.drought_memory,3), round(p.embolie,3), round(p.age_years,2)]
w0 = gs["week"]
def sauve():
    met = [(w, weather_at(seed, w)) for w in range(w0, gs["week"])]
    pickle.dump(dict(fond=list(fond.values()), morts=morts, levees=levees, tuiles=dict(tuiles), met=met,
        chron=srv.cmd_perf_report({})["chronique"], fin=[(_cle(p), t, round(p.age_years,1)) for p,t in cur.values()]), open(out, "wb"))
while gs["week"] - 1 < sem:
    w = gs["week"]; av = recense()
    gestes = [i for i in cur if i not in av]
    for i in gestes: morts.append((w, *(_cle(cur[i][0]), cur[i][1]), cur[i][0].position, "geste", etat(cur[i][0])))
    r = srv.cmd_step_week({}); assert r.get("ok"), r
    # `cmd_step_week` fait jouer l'automate APRÈS le tick : ses arrachages tombent ici avec "tick"
    ap = recense(); ecos = gs["eco"]
    for i, (p, t) in av.items():
        if i in fond: fond[i]["h"].append([w] + etat(p) + [round(ecos[t].humidite.at_plot(*p.position),2), round(ecos[t].lumiere.light_received(p),3)])
        if i not in ap:
            from sim.causes_bilan import cause_amont
            morts.append((w, _cle(p), t, p.position, cause_amont(p, ecos[t]) if p.reserves <= 0 else "autre", etat(p)))
            if i in fond: fond[i]["mort"] = w
    for i, (p, t) in ap.items():
        if i not in av: levees.append((w, _cle(p), t, p.position)); ref[i] = (p, t)
    cur = ap
    for t in gs["tiles"]:
        h = [x for row in ecos[t.tile_id].humidite.data for x in row]
        s = getattr(ecos[t.tile_id], "eau_surface", None)
        sv = sum(x for row in s.data for x in row)/len(h) if s else 0
        tuiles[t.tile_id].append((w, round(sum(h)/len(h),3), round(sum(x>2.6 for x in h)/len(h),3), round(sum(x<.3 for x in h)/len(h),3), round(sv,3), sum(1 for p in t.plants if p.is_alive)))
    if (w % 52) == 0:
        sauve()
        print(mode, "an", w//52, len(ap), "vivants", len({_cle(p) for p,_ in ap.values()}), "esp", f"{(time.time()-t0)/60:.1f} min", flush=True)
sauve()
