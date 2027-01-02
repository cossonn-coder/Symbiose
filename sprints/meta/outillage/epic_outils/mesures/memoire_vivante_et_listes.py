# Essai de la correction 1 (sprint_outils_limites), depuis data/code : la mémoire que Python tient vraiment (`vivant`) face à la somme de tout ce qu on atteint depuis la partie (`liste`).
# L écart qui ne bouge plus = aucune fuite hors des listes. 25 min pour vingt ans ; le recensement gonfle `rss`, à ne pas lire.
# argv : graine ans. Mémoire tenue par chaque liste (Mo, objets partagés comptés une fois), pour un relevé tous les 2 ans dès l'an 10.
import gc, sys, time, types, json
from collections import Counter
sys.path.insert(0, ".")
from tools.simserver.server import SimServer
import sys, os, json, time, ctypes, tempfile, re
class M(ctypes.Structure): _fields_ = [(n, ctypes.c_size_t) for n in "arena ordblks smblks hblks hblkhd usmblks fsmblks uordblks fordblks keepcost".split()]
libc = ctypes.CDLL("libc.so.6"); libc.mallinfo2.restype = M
def rss(): return int(next(l for l in open("/proc/self/status") if l.startswith("VmRSS")).split()[1]) / 1024
def pym():
    with tempfile.TemporaryFile() as f:
        v = os.dup(2); os.dup2(f.fileno(), 2); sys._debugmallocstats(); os.dup2(v, 2); os.close(v)
        f.seek(0); t = f.read().decode()
    n = lambda cle: int(re.search(cle + r".*?=\s*([\d,]+)", t)[1].replace(",", "")) / 2**20
    return {"arenes": round(n("arenas allocated current") * 1, 1) if 0 else round(int(re.search(r"([\d,]+) arenas \* ", t)[1].replace(",", "")) * 1.0, 1),
            "vivants": round(n(r"bytes in allocated blocks"), 1), "trous": round(n(r"bytes in available blocks"), 1), "pools_vides": round(n(r"unused pools \* "), 1)}
graine, ans = int(sys.argv[1]), int(sys.argv[2])
srv = SimServer(); srv.cmd_init({"config": "full", "seed": graine}); srv.cmd_automate({"op": "on"})
STOP = (type, types.ModuleType, types.FunctionType, types.BuiltinFunctionType, types.MethodType, types.CodeType)
def poids(o, vus, ty=None):
    tot, pile = 0, [o]
    while pile:
        x = pile.pop()
        if id(x) in vus or isinstance(x, STOP): continue
        vus.add(id(x)); n = sys.getsizeof(x); n = (n + 15) // 16 * 16; tot += n
        if ty is not None: ty[type(x).__name__] += n
        pile.extend(gc.get_referents(x))
    return tot / 2**20
def rss(): return int(next(l for l in open("/proc/self/status") if l.startswith("VmRSS")).split()[1]) / 1024
t0 = time.time()
for s in range(1, 52 * ans + 1):
    r = srv.cmd_step_week({}); json.dumps(r); del r
    if s % 104 == 0 and s >= 104:
        vus = tout = None; gc.collect(); mi = libc.mallinfo2(); viv = pym()["vivants"] + (mi.uordblks + mi.hblkhd) / 2**20; gs = srv.engine.game_state; vus = {id(gs), id(vars(srv)), id(srv), id(srv.engine), id(vars(srv.engine))}; d = {}
        P = [p for t in gs["tiles"] for p in t.plants]
        b = gs["player_seed_bank"]
        d["graines"] = poids(b, vus)
        lig = [p for p in P if getattr(p.plant_class, "ligneux", False)]; hb = [p for p in P if not getattr(p.plant_class, "ligneux", False)]
        vus |= {id(t) for t in gs["tiles"]}   # une plante ne doit pas ramener tout le jardin
        d["ligneux"] = poids(lig, vus); d["herbes"] = poids(hb, vus)
        vus -= {id(t) for t in gs["tiles"]}
        for e in gs["eco"].values(): vus.add(id(e)); vus.add(id(vars(e)))
        garde = []; noms = sorted({k for e in gs["eco"].values() for k in vars(e)})
        for k in noms: L = [vars(e).get(k) for e in gs["eco"].values()]; garde.append(L); d["eco." + k] = poids(L, vus)
        for k in ("automate_journal", "automate_resume"): d[k] = poids(gs.get(k), vus)
        for k, v in gs.items(): d["gs." + str(k)] = poids(v, vus)
        for n, o in (("srv", srv), ("eng", srv.engine)):
            for k, v in vars(o).items(): d[n + "." + k] = poids(v, vus)
        tout = sum(sys.getsizeof(x) for x in gc.get_objects()) / 2**20
        arbres = {k: len(v) for k, v in b.lots.items()}
        print(json.dumps({"vivant": round(viv, 2), "liste": round(sum(d.values()), 2), "an": s // 52, "rss": round(rss(), 1), "blocs": sys.getallocatedblocks(), "plantes": len(P), "ligneux": len(lig), "graines": sum(arbres.values()),
              "suivi_gc_mo": round(tout, 1), "s": round(time.time() - t0), "mo": {k: round(v, 3) for k, v in sorted(d.items(), key=lambda x: -x[1]) if v >= .03}, "lots": arbres}), flush=True)
