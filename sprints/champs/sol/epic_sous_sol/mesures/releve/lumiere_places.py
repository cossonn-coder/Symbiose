"""Relève : où fait-il clair ? Lumière au sol moyenne des semaines 14 à 40, ans 1 à 3, et places libres au départ. python3 -B lumiere_places.py <graine>"""
import sys, json; sys.path.insert(0, '.')
from tools.simserver.server import SimServer
from tools.simserver.chronique import _cle
s = SimServer(); s.cmd_init({"config":"full","seed":int(sys.argv[1])}); s._snapshot = lambda *a, **k: {}; g = s.engine.game_state
som = {t.tile_id: [[0.0]*g["eco"][t.tile_id].cols for _ in range(g["eco"][t.tile_id].rows)] for t in g["tiles"]}; n = 0
pris = {t.tile_id: sorted({(*p.position, _cle(p)) for p in t.plants}) for t in g["tiles"]}
for w in range(140):
    s.cmd_step_week({})
    if 14 <= g["week"] % 52 <= 40:
        n += 1
        for t in g["tiles"]:
            e = g["eco"][t.tile_id]
            for r in range(e.rows):
                for c in range(e.cols): som[t.tile_id][r][c] += e.lumiere.at_plot(r, c)
json.dump(dict(lum={k: [[round(x/n, 2) for x in l] for l in v] for k, v in som.items()}, pris=pris), sys.stdout)
