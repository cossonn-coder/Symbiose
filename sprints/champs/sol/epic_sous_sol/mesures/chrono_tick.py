"""Où part le temps d'une semaine de jeu ? Chronomètre posé sur chaque étape appelée DIRECTEMENT par le tick.
Usage, depuis data/code/ : PYTHONPATH=. python3 -B <ce fichier> <graine> <ans>
Contrairement à cProfile, il ne ralentit pas l'intérieur des étapes : les parts sont justes. Lecture seule, automate éteint.
"""
import functools, json, sys, time, types
from collections import defaultdict
import sim.engine.boucle as B
from tools.profile_monde import _build_engine_full

graine, ans = int(sys.argv[1]), int(sys.argv[2])
moteur = _build_engine_full(graine)
cumul, appels, pile = defaultdict(float), defaultdict(int), [0]

def chronometrer(nom, f):
    @functools.wraps(f)
    def g(*a, **k):
        if pile[0]:                      # déjà dans une étape : compté par elle
            return f(*a, **k)
        pile[0], t = 1, time.process_time()
        try:
            return f(*a, **k)
        finally:
            pile[0] = 0; cumul[nom] += time.process_time() - t; appels[nom] += 1
    return g

noms = set(B.Engine.tick_semaine.__code__.co_names)
for n in noms:                           # fonctions du module, puis méthodes du moteur et du sol
    f = B.__dict__.get(n)
    if isinstance(f, types.FunctionType): setattr(B, n, chronometrer(n, f))
    f = getattr(B.Engine, n, None)
    if isinstance(f, types.FunctionType): setattr(B.Engine, n, chronometrer(n, f))
Eco = type(next(iter(moteur.game_state["eco"].values())))
for n in noms:
    f = getattr(Eco, n, None)
    if isinstance(f, types.FunctionType) and not n.endswith("_at"): setattr(Eco, n, chronometrer(n, f))

sortie = []
for an in range(1, ans + 1):
    cumul.clear(); appels.clear(); t = time.process_time(); n_pl = n_rac = 0
    for _ in range(52):
        moteur.tick_semaine()
        viv = [p for tu in moteur.tiles for p in tu.plants if p.is_alive]
        n_pl += len(viv); n_rac += sum(len(p.root_plots) for p in viv)
    total = time.process_time() - t
    sortie.append(dict(graine=graine, an=an, tick_ms=1000 * total / 52, plantes=n_pl / 52, parcelles_racinees=n_rac / 52,
                       etapes={k: 1000 * v / 52 for k, v in sorted(cumul.items(), key=lambda x: -x[1])}))
    print(f"g{graine} an {an} tick {1000*total/52:.0f} ms, {n_pl/52:.0f} plantes, couvert {sum(cumul.values())/total:.0%}", flush=True)

# Coût d'une grille de plus : on rejoue les étapes de sol sur l'état final (l'état est jeté ensuite).
def rejouer(nom, *a, n=20, par_tuile=None):
    t = time.process_time()
    for _ in range(n):
        for tu in moteur.tiles:
            e = moteur._eco(tu); getattr(e, nom)(*(par_tuile(tu) if par_tuile else a))
    return 1000 * (time.process_time() - t) / n
grilles = dict(reseau_fongique=rejouer("tick_mycelium"), eau=rejouer("tick_hydrology", par_tuile=lambda tu: (tu.soil_type,)),
               diffusion_actuelle=rejouer("tick_diffusion"))
print("grille en plus, ms par semaine :", {k: round(v, 1) for k, v in grilles.items()})
json.dump(dict(ans=sortie, grilles=grilles), open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
