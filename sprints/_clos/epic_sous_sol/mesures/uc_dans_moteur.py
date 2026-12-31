"""Trois use cases joués DANS la copie du moteur, avec `proto_sol.py` (epic Sous-sol, étape 2). Brouillon de mesure.
Depuis `data/code` de la copie :  python3 -B uc_dans_moteur.py sec|terres|moutarde|couvert <graine> [ref] [p=0.2]
`sec` (UC-3) : monde complet, premier été sans une goutte de la mi-juin à début septembre. `terres` (UC-9) : même plante sur sable et sur argile, printemps très
arrosé puis été sec. `moutarde` (UC-6) : un an de moutarde ou de blé, puis du plantain, terre pauvre en phosphore.
`couvert` : après un blé, terre nue ou moutarde semée en septembre ; où est l'azote à la fin de l'hiver. `ref` : moteur sans le sous-sol neuf."""
import sys, statistics as st
from collections import Counter, defaultdict
from plants import PLANT_CATALOGUE as P
import sim.engine.boucle as Bo
from sim.weather import WeatherEvent
from calendrier import wiy_de
mode, seed, ref = sys.argv[1], int(sys.argv[2]), 'ref' in sys.argv
FORCE = {}                                  # semaine absolue -> genre de temps imposé
ws = Bo.weather_state
def meteo(sd, week, *a):
    e, t, n = ws(sd, week, *a); k = FORCE.get(week)
    return (WeatherEvent(k, .5, 1, "global"), t, {"Sécheresse": .5, "Pluie prolongée": .97}[k]) if k else (e, t, n)
Bo.weather_state = meteo
CLE = {c: k for k, c in P.items()}; m = lambda x: st.mean(x) if x else 0.0
import proto_sol as PS

if mode == 'sec':
    from tools.simserver.server import SimServer
    from tools.simserver.chronique import _cle
    s = SimServer(); assert s.cmd_init({"config": "full", "seed": seed})["ok"]; s._snapshot = lambda *a, **k: {}; g = s.engine.game_state
    if not ref: PS.installer(s.engine, {'sol', 'reseaux'})
    for w in range(12, 25): FORCE[w] = "Sécheresse"
    GR = {"herbes à racines courtes": lambda k: k in ("achillee", "fraisier", "pissenlit", "myrtille", "violette", "menthe", "thym"), "autres herbes": lambda k: k in ("plantain", "trefle", "minette", "ortie", "dactyle", "fetuque"),
          "consoude": lambda k: k == "consoude", "arbres": lambda k: k in ("pommier", "cerisier", "chene", "hetre", "charme", "noisetier", "bouleau", "sapin", "noyer", "frene", "figuier")}
    morts0 = 0; DEB = {id(p) for t in g['tiles'] for p in t.plants}
    while g["week"] < 34:
        s.cmd_step_week({}); w = g["week"]
        L = defaultdict(list)
        for t in g["tiles"]:
            for p in t.plants:
                if p.is_alive and id(p) in DEB:
                    for n, f in GR.items():
                        if f(_cle(p)): L[n].append(p)
        e = {} if ref else PS.etat()
        print(f"sem {wiy_de(w):2d} {'SEC' if w in FORCE else '   '} | " + ("haut %.2f milieu %.2f fond %.2f" % tuple(m([v[i] for k, v in e.items() if k != 'NE']) for i in (3, 4, 5)) if e else "humidité %.2f" % m([m(sum(g["eco"][t.tile_id].humidite.data, [])) for t in g["tiles"]]))
              + " | " + " ; ".join(f"{n} : en soif {sum((p._s < .6 if hasattr(p, '_s') else p.drought_memory > .2) for p in v)}/{len(v)}, soif pleine {sum(getattr(p, '_s', 1) < .3 for p in v)}, signe actuel {sum(p.drought_memory > .2 for p in v)}, feuillage {m([p.feuillage for p in v]):.2f}" for n, v in L.items()), flush=True)
    print("morts de l'été sec, vivaces au sec :", dict(Counter(x[0] for x in PS.MORTS[morts0:] if x[2] == 'sec' or x[3] == 'desséchée')))
else:
    from sim.engine import Engine
    from bancs.base import build_banc_tile
    def banc(specs, n):
        tiles, ecos = [], {}
        for i, (nom, sol) in enumerate(specs):
            t, e = build_banc_tile(nom, sol, n, n, i*(n*50+100.0), 0.0, humidite=1.2, fertilite=1.0, microbiome=0.3)
            e.seed_bank.germination_candidates = lambda *a, **k: []; e.category_density = lambda *a: 0.0
            tiles.append(t); ecos[t.tile_id] = e
        return Engine({"tiles": tiles, "eco": ecos, "seed": seed})
    PS.PROFILS = {x: ((x, x, 1.0),) for x in ("terre", "sable", "argile")}
    if mode == 'terres':
        ES = ("plantain", "tomate", "carotte", "thym")
        en = banc([(k+' '+sol, sol) for k in ES for sol in ("sable", "argile")], 6)
        if not ref: PS.installer(en, {'sol'})
        for t in en.tiles:
            t.plants[:] = []
        for w in range(3, 14): FORCE[w] = "Pluie prolongée"
        for w in range(14, 25): FORCE[w] = "Sécheresse"
        cum = defaultdict(lambda: [0.0, 0.0])
        for w in range(1, 27):
            if w == 7:                                  # semis du 1er mai, après le froid
                for t in en.tiles:
                    for r in (0, 2, 4):
                        for c in (0, 2, 4): t.add_plant(P[t.tile_id.split()[0]], r, c)
            en.tick_semaine()
            for t in en.tiles:
                L = [p for p in t.plants if p.is_alive]
                if w >= 3: cum[t.tile_id][w >= 14] += sum(p.bilan_net for p in L)/9
            if w in (13, 24):
                for t in en.tiles:
                    L = [p for p in t.plants if p.is_alive]; e = en._eco(t)
                    print(f"graine {seed} {'fin des pluies' if w == 13 else 'fin du sec    '} {t.tile_id:16s} vivantes {len(L)}/9, taille {m([p.growth_factor for p in L]):.2f}, feuillage {m([p.feuillage for p in L]):.2f}, bilan cumulé {cum[t.tile_id][w >= 14]:+.2f}, "
                          f"soif {m([p.drought_memory for p in L]):.2f}, limitant {Counter(p.limitant for p in L).most_common(2)}, humidité {m(sum(e.humidite.data, [])):.2f}")
    if mode == 'moutarde':
        for pv in [float(a[2:]) for a in sys.argv if a.startswith('p=')] or [.2]:
            for libre in (True,):          # azote tenu, ou libre
                PS.CELL.clear(); PS.HORS.clear(); PS.TILES.clear(); PS.G.clear(); PS.G.update(kind="", t=defaultdict(float))
                en = banc([("blé", "terre"), ("moutarde", "terre")], 6); PS.installer(en, {'sol', 'reseaux'}); O = defaultdict(list)
                for w in range(104):
                    an, wiy = w//52, w % 52+1
                    for t in en.tiles:
                        e = en._eco(t); eq = e._eq; cl = (P["ble"] if t.tile_id == "blé" else P["moutarde"]) if an == 0 else P["plantain"]
                        if wiy < 14:
                            if wiy == 1: t.plants[:] = []
                            occ = {p.position for p in t.plants if p.is_alive}
                            for r in (0, 2, 4):
                                for c in (0, 2, 4):
                                    if (r, c) not in occ: t.add_plant(cl, r, c)
                        e.p.fill(pv*eq[1]); e._nut[0][1] = [pv*.8*eq[1]]*36; e._nut[1][1] = [pv*.6*eq[1]]*36
                        if not libre: e.n.fill(eq[0]); e.k.fill(eq[2])
                    en.tick_semaine()
                    for t in en.tiles:
                        e = en._eco(t); L = [p for p in t.plants if p.is_alive]; M_ = PS.G["myc"][0]
                        O[t.tile_id].append(dict(myc=m([M_.get(e._base+i, 0.0) for i in range(36)]), net=m([p.bilan_net for p in L]), t=m([p.growth_factor for p in L]), n=m(sum(e.n.data, []))/e._eq[0], nm=m(e._nut[0][0])/e._eq[0], nb=len(L)))
                f = lambda k, c, a, b: m([x[c] for x in O[k][52+a-1:52+b]])
                e = lambda c, a, b: 100*(f('moutarde', c, a, b)/f('blé', c, a, b)-1) if f('blé', c, a, b) else 0
                print(f"graine {seed}, P {pv}, azote {'libre' if libre else 'tenu'} | réseau au 1er printemps blé {O['blé'][54]['myc']:.2f}, moutarde {O['moutarde'][54]['myc']:.2f}, fin d'an 2 {O['blé'][103]['myc']:.2f} / {O['moutarde'][103]['myc']:.2f}"
                      f" | plantain après moutarde, bilan net sem. 4-13 {e('net', 4, 13):+.0f} %, 14-26 {e('net', 14, 26):+.0f} % ; taille sem. 13 {e('t', 13, 13):+.0f} %, sem. 26 {e('t', 26, 26):+.0f} %"
                      f" | azote du haut puis du milieu, sem. 39 de l'an 1 : blé {O['blé'][38]['n']:.2f} {O['blé'][38]['nm']:.2f}, moutarde {O['moutarde'][38]['n']:.2f} {O['moutarde'][38]['nm']:.2f} ; sem. 51 : {O['blé'][50]['n']:.2f} {O['blé'][50]['nm']:.2f} / {O['moutarde'][50]['n']:.2f} {O['moutarde'][50]['nm']:.2f}", flush=True)
    if mode == 'couvert':
        en = banc([("nue", "terre"), ("moutarde", "terre")], 6); PS.installer(en, {'sol', 'reseaux'})
        for w in range(1, 53):
            for t in en.tiles:
                if w == 7 or w == 24: t.plants[:] = []
                if w == 7 or (w == 24 and t.tile_id == "moutarde"):
                    for r in range(6):
                        for c in range(6): t.add_plant(P["ble"] if w == 7 else P["moutarde"], r, c)
            en.tick_semaine()
            if w in (23, 32, 40, 52):
                for t in en.tiles:
                    e = en._eco(t); eq = e._eq[0]; L = [p for p in t.plants if p.is_alive]
                    print(f"graine {seed} semaine {w} {t.tile_id:9s} azote haut {m(sum(e.n.data, []))/eq:.2f}, milieu {m(e._nut[0][0])/eq:.2f}, fond {m(e._nut[1][0])/eq:.2f} ; {len(L)} plantes, taille {m([p.growth_factor for p in L]):.2f}")
