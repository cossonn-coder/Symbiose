"""Suite de `uc_dans_moteur.py` : ce qu'aucun essai n'avait encore joué dans la copie du moteur. Brouillon de mesure.
Depuis `data/code` de la copie :  python3 -B uc_dans_moteur_2.py allee|pied|profondeur <graine>
`allee` (UC-1) : un pommier adulte à 25 cm du bord ; la terre d'en face laissée telle quelle, ou nourrie et arrosée. `pied` (UC-2) : 60 graines de plantain sous
un pommier adulte, ou en terre libre. `profondeur` (DEC-24) : trois lignées de plantain, racines ×0,7 / ×1 / ×1,3 vers le bas, contre un coût en sucres."""
import sys, statistics as st
from collections import Counter, defaultdict
from plants import PLANT_CATALOGUE as P
import sim.engine.boucle as Bo, sim.monde_complet as MC, sim.bilan as B
from sim.weather import WeatherEvent
from sim.engine import Engine
from bancs.base import build_banc_tile
from fields.seedbank import grain_sauvage, deposer_grain_sauvage
from calendrier import wiy_de
import proto_sol as PS
mode, seed = sys.argv[1], int(sys.argv[2]); m = lambda x: st.mean(x) if x else 0.0
FORCE = {}; ws = Bo.weather_state
def meteo(sd, week, *a):
    e, t, n = ws(sd, week, *a); k = FORCE.get(week)
    return (WeatherEvent(k, .5, 1, "global"), t, {"Sécheresse": .5, "Pluie prolongée": .97}[k]) if k else (e, t, n)
Bo.weather_state = meteo; WS = meteo
MOD = [(PS.EcoFields, x) for x in ("tick_hydrology", "tick_decomposition")] + [(PS.Cr.CroissanceMixin, "_apply_uptake"), (PS.Cr, "eau_percue"), (PS.Fe, "eau_percue"), (PS.Cr, "facteur_nutrition"), (PS.NP, "nutrition_plante"), (B, "part_racinaire"), (PS.Cr, "pression_parasite")]
ORIG = [getattr(o, n) for o, n in MOD]
PS.PROFILS = {x: ((x, x, 1.0),) for x in ("terre", "sable", "argile")}; PS.PROFILS["terre"] = (("terre", "terre", 1.0),)
def banc(specs, n, ecart, neuf=True):
    for (o, k), v in zip(MOD, ORIG): setattr(o, k, v)
    Bo.weather_state = WS
    for x in (PS.CELL, PS.HORS, PS.TILES, PS.G): x.clear()
    PS.G.update(kind="", t=defaultdict(float)); tiles, ecos = [], {}
    for i, (nom, sol) in enumerate(specs):
        t, e = build_banc_tile(nom, sol, n, n, i*(n*50+ecart), 0.0, humidite=1.2, fertilite=1.0, microbiome=0.3)
        e.seed_bank.germination_candidates = lambda *a, **k: []; e.category_density = lambda *a: 0.0
        tiles.append(t); ecos[t.tile_id] = e
    en = Engine({"tiles": tiles, "eco": ecos, "seed": seed})
    if neuf: PS.installer(en, {'sol', 'reseaux'})
    return en
def arbre(t, r, c):
    p = t.add_plant(P["pommier_"] if "pommier_" in P else POM, r, c); MC._mettre_adulte(p, seed, 1); MC._pre_vieillir_arbre(p, seed, 1); return p
from plants import perennials
POM = next(c for c in vars(perennials).values() if isinstance(c, type) and getattr(c, "name", "") == "Pommier")

if mode == 'allee':
    for neuf, soin in ((False, False), (False, True), (True, False), (True, True)):
        en = banc([("A", "terre"), ("B", "terre")], 6, 50.0, neuf); A, Bt = en.tiles; p = arbre(A, 3, 5); net, nut, soif = [], [], []
        for w in range(1, 79):
            e = en._eco(Bt); f = en._eco(A)
            if soin and w > 4:
                for z, k in ((e.n, 0), (e.p, 1), (e.k, 2)): z.fill(2*PS.equilibre_roche("terre")[k])
                for r in range(6):
                    for c in range(6): e.humidite.set(r, c, max(e.humidite.at_plot(r, c), 1.6))
            en.tick_semaine()
            if p.is_alive and 7 <= wiy_de(w) <= 30: net.append(p.bilan_net); nut.append(PS.NP.nutrition_plante(p, f)[0]); soif.append(getattr(p, '_s', 1))
        print(f"graine {seed} {'sous-sol neuf' if neuf else 'jeu actuel   '} en face {'nourri, arrosé' if soin else 'laissé tel quel'} : pommier {'vivant' if p.is_alive else 'mort'}, bilan net moyen de mai à octobre {m(net):+.3f}, nourriture reçue {m(nut):.2f}, eau reçue {m(soif):.2f}")
if mode == 'pied':
    import sim.succession; Su = sys.modules["sim.succession"]; ol = Su._lever_grains_en_attente
    for neuf in (False, True):
        def lever(gs, tile, eco, *a, **k):
            SB = type(eco.seed_bank); on = SB.niche_index
            SB.niche_index = lambda s, r, c, l, rd, di, sm: on(s, r, c, l, min(1.0, eco.couverture_sol.at_plot(r, c)), di, sm)
            try: return ol(gs, tile, eco, *a, **k)
            finally: SB.niche_index = on
        Su._lever_grains_en_attente = lever if neuf else ol
        en = banc([("sous l'arbre", "terre"), ("terre libre", "terre")], 8, 600.0, neuf); arbre(en.tiles[0], 4, 4); c0 = P["plantain"]
        pl = [(r, c) for r in range(2, 7) for c in range(2, 7) if (r, c) != (4, 4)][:20]; nes = Counter(); V = set()
        from plants.base.instance import PlantInstance
        mod = PlantInstance(plant_class=c0, position=(0, 0))
        for t in en.tiles:
            for r, c in pl:
                for _ in range(3): deposer_grain_sauvage(t, r, c, grain_sauvage(c0, dict(mod.genes), {}, "chute", 0, None, None))
        for w in range(1, 31):
            en.tick_semaine()
            for t in en.tiles:
                for p in t.plants:
                    if p.plant_class is c0 and id(p) not in V: V.add(id(p)); nes[t.tile_id] += 1; en._garde = getattr(en, '_garde', []) + [p]
        for t in en.tiles:
            L = [p for p in t.plants if p.is_alive and p.plant_class is c0]; e = en._eco(t)
            print(f"graine {seed} {'sous-sol neuf' if neuf else 'jeu actuel   '} {t.tile_id:13s} : {nes[t.tile_id]:2d} levées sur 60 graines, {len(L)} vivantes en octobre, taille {m([p.growth_factor for p in L]):.2f}, stade {m([p.current_stage for p in L]):.1f}, eau reçue {m([getattr(p, '_s', 1) for p in L]):.2f}, lumière {m([e.lumiere.at_plot(*q) for q in pl]):.2f}, limitant {Counter(p.limitant for p in L).most_common(2)}")
if mode == 'profondeur':
    COUT = .10                                       # part de la production, par unité de profondeur en plus [supposé]
    et0 = PS.etages
    def etages(p, e):
        h = getattr(p, '_h', 1.0); g = et0(p, e); g = [g[0], g[1]*h, g[2]*h*h] if h >= 1 else [g[0], g[1]*h, g[2]*h*h]; z = sum(g); return [x/z for x in g]
    PS.etages = etages
    for temps in ("Pluie prolongée", "Sécheresse"):
        FORCE.clear(); FORCE.update({w: temps for w in range(12, 27)})
        en = banc([(f"{sol} x{h}", sol) for sol in ("sable", "terre") for h in (.7, 1.0, 1.3)], 6, 300.0)
        pr = B.part_racinaire; B.part_racinaire = lambda p, x, pr=pr: pr(p, x) + COUT*(getattr(p, '_h', 1.0)-1)*x
        cum = defaultdict(float)
        for w in range(1, 27):
            if w == 3:
                for t in en.tiles:
                    for r in (0, 2, 4):
                        for c in (0, 2, 4): t.add_plant(P["plantain"], r, c)._h = float(t.tile_id.split('x')[1])
            en.tick_semaine()
            if w >= 12:
                for t in en.tiles: cum[t.tile_id] += sum(p.bilan_net for p in t.plants if p.is_alive)/9
        print(f"graine {seed} {temps:16s} " + " | ".join(f"{t.tile_id} : bilan {cum[t.tile_id]:+.1f}, vivantes {sum(p.is_alive for p in t.plants)}, eau {m([p._s for p in t.plants if p.is_alive]):.2f}" for t in en.tiles))
