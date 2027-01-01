# Essai AVANT accord : mémoire et arbres sur N ans avec automate, jeu actuel (0) ou limites posées (1).
# Limites : conflits réglés jetés, graines du joueur mortes à 10 ans, journal de l'automate coupé à 3 ans,
# ligneux épargnés. Rien n'est changé au dépôt. argv : limites(0/1) graine ans
import sys, gc, time
sys.path.insert(0, '.')
from tools.simserver.server import SimServer
from tools.jardinier_auto import perception, tutelle
from sim.seeds import PlayerSeedBank
lim, graine, ans = sys.argv[1] == '1', int(sys.argv[2]), int(sys.argv[3])
srv = SimServer(); srv.cmd_init({"config": "full", "seed": graine}); srv.cmd_automate({"op": "on"})
gs = srv.engine.game_state
lig = lambda p: bool(getattr(p.plant_class, 'ligneux', False))
if lim:
    vrai = tutelle.est_ferale
    perception.est_ferale = lambda p, t, c: not lig(p) and vrai(p, t, c)
def rss(): return int(next(l for l in open('/proc/self/status') if l.startswith('VmRSS')).split()[1]) / 1024
ages, t0 = {}, time.time()
for s in range(1, 52 * ans + 1):
    srv.cmd_step_week({})
    gs = srv.engine.game_state
    if lim:
        for ti in gs['tiles']: ti.conflicts[:] = [c for c in ti.conflicts if not c.resolved]
        if s % 13 == 0:
            j = gs.get("automate_journal", []); j[:] = [e for e in j if e["semaine"] > s - 156]
            neuf = {}
            for lot in gs["player_seed_bank"].lots.values():
                for g in lot: neuf[id(g)] = ages.get(id(g), s)
                lot[:] = [g for g in lot if neuf[id(g)] > s - 520]
            ages = {id(g): neuf[id(g)] for lot in gs["player_seed_bank"].lots.values() for g in lot}
    if s % 104 == 0:
        gc.collect()
        P = [p for ti in gs['tiles'] for p in ti.plants if p.is_alive]
        L = [p for p in P if lig(p)]
        print(f"lim {int(lim)} graine {graine} an {s//52} rss {rss():.1f} blocs {sys.getallocatedblocks()} plantes {len(P)} ligneux {len(L)} "
              f"couverts {sum(len(p.foliar_plots) for p in L)} conflits {sum(len(ti.conflicts) for ti in gs['tiles'])} "
              f"graines {sum(len(l) for l in gs['player_seed_bank'].lots.values())} journal {len(gs.get('automate_journal', []))} {time.time()-t0:.0f}s", flush=True)
