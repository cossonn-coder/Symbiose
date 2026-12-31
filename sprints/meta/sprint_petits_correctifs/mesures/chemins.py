"""Deux chemins de maîtrise (tronçon 02), sur le vrai pont, monde « full ».
Usage : python3 chemins.py <graine> <années>. Le jardinier sème 8 fraisiers au clair la première
semaine, puis ne fait plus rien. Le palier 2 du fraisier est donné au départ (il s'obtient en levant
des stagnations, ce que ce tronçon ne touche pas)."""
import collections, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / "data/code")); sys.dont_write_bytecode = True
from tools.simserver.server import SimServer
from sim import maitrise as M, carnet
from sim.actions import planter
from sim.seeds import Seed
g, ans = int(sys.argv[1]), int(sys.argv[2])
s = SimServer(); s.cmd_init({"config": "full", "seed": g}); gs = s.engine.game_state; j = gs["current_player"]
debut = {id(p) for t in gs["tiles"] for p in t.plants}
garde = [p for t in gs["tiles"] for p in t.plants]
print(g, "ouverture, origines :", {p.origine for p in garde})
M.ensure_player_maitrise(gs, j)["objets"]["fraisier"] = {"palier": 2, "preuves": 0}
places = sorted(((-gs["eco"][t.tile_id].lumiere.at_plot(r, c), t.tile_id, r, c, t) for t in gs["tiles"] for r in range(t.grid_rows)
                 for c in range(t.grid_cols) if t.is_valid_plot(r, c) and t.soil_type == "terre"
                 and not any(p.position == (r, c) for p in t.plants)), key=lambda x: x[:4])[::7][:8]
for _l, _i, r, c, t in places:
    gs["player_seed_bank"].add(Seed(species="fraisier")); gs["vigueur"][j]["courante"] = 100.0
    planter(gs, j, t, gs["eco"][t.tile_id], "fraisier", r, c)
print(g, "semés :", len(places), "grains en terre :", sum(x.species == "fraisier" and x.origine == "joueur" for t in gs["tiles"] for l in t.grains_en_attente.values() for x in l))
vus = {}; pal = (2, 0); succ = 0; t0 = time.time()
for w in range(ans * 52):
    s.cmd_step_week({})
    for t in gs["tiles"]:
        for p in t.plants:
            if id(p) not in debut and id(p) not in vus: vus[id(p)] = p
    o = M.ensure_player_maitrise(gs, j)["objets"]
    n = (o["fraisier"]["palier"], o["fraisier"]["preuves"])
    if n != pal: print(g, f"sem {w+1} fraisier palier {n[0]}, preuves {n[1]}"); pal = n
    n = o.get("succession")
    if n and (n["palier"], n["preuves"]) != succ: succ = (n["palier"], n["preuves"]); print(g, f"sem {w+1} succession palier {succ[0]}, preuves {succ[1]}")
C = collections.Counter((p.plant_class.name, p.origine) for p in vus.values() if hasattr(p.plant_class, "age_curve") or p.plant_class.name in ("Fraisier", "Framboisier"))
print(g, "nés au jardin :", dict(C))
comptees = gs["maitrise"][j]["_detection"]["comptees"]
print(g, "comptées :", collections.Counter((p.plant_class.name, p.origine) for p in comptees))
for e in carnet.carnet_lire(gs, j, {"concept": "succession"}):
    if "arbre" in e["texte"] or "boise" in e["texte"]: print(g, e["semaine"], e["texte"])
print(g, f"{time.time()-t0:.0f} s")
