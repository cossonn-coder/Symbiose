"""
SYMBIOSE — tests/test_tas_de_terre.py
DÉPLACER UN TAS DE TERRE à la bêche (petits correctifs ④ c).
Règle : `docs/champs/sol/conception_trou_de_beche.md`, point 1 bis.

  - la pelletée : la terre change de parcelle, le registre suit, un trou se rebouche ;
  - les plantes et les graines du tas ;
  - les refus, Vigueur entière ;
  - la mare : on peut la combler, et un trou qu'elle avait gagné la quitte s'il émerge ;
  - 52 semaines de jeu : altitude et registres d'accord, un monde sans tas n'en sait rien.

Usage (depuis data/code/) :
  python3 -m tests.test_tas_de_terre
"""
import copy
import sys

from constants import PLOT_CM
from fields import init_eco
from fields.ecofields.constants import CREUSER_DELTA
from fields.seedbank import GrainEnAttente
from plants import PERENNIAL_CATALOGUE, PLANT_CATALOGUE
from sim import tas_de_terre as TT, trous as T, vigueur as V
from sim.actions import COUTS, creuser, porter_terre
from sim.actions.deblocage import est_debloque
from sim.coup_de_beche import refus_de_porter
from sim.mare_agrandie import fond_de_mare
from sim.mare_initiale import ALT_BERGE, ALT_FOND, DEBIT_BERGE, DEBIT_FOND, MARE_BERGE, MARE_FOND
from sim.outils import capacite_coupe
from tools.simserver.server import SimServer
from world import Tile

J1 = "j1"
CAT = {**PLANT_CATALOGUE, **PERENNIAL_CATALOGUE}
P, NORD, LOIN = (3, 3), (2, 3), (6, 6)
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {name}" + (f" — {detail}" if detail and not cond else ""))


def _monde(alt=20.0, cote=8, soil="argile"):
    """Une tuile plate. Creuser en P met le tas au NORD."""
    tile = Tile(tile_id="T0", soil_type=soil, grid_rows=cote, grid_cols=cote)
    eco = init_eco("T0", cote, cote, humidite=1.5, fertilite=1.0, microbiome=1.0)
    eco.altitude.fill(alt)
    eco.epaisseur_sol.fill(0.0)
    gs = {"tiles": [tile], "eco": {"T0": eco}, "current_player": J1, "week": 20, "log": [],
          "seed": 42}
    V.ensure_player(gs, J1)["courante"] = 1000.0
    return gs, tile, eco


def _tas(gs):
    return {(r, c): cm for r, c, cm in gs.get(TT.CLE, {}).get("T0", ())}


def _forger(gs, eco, p, cm):
    """Un tas de `cm` sur `p`, terre venue de nulle part."""
    eco.altitude.add(*p, cm)
    TT.ajouter(gs, "T0", *p, cm)


def test_pelletee():
    print("[une pelletée]")
    gs, tile, eco = _monde()
    total = eco.altitude.total()
    creuser(gs, J1, tile, eco, *P)
    check("creuser note le tas", _tas(gs) == {NORD: CREUSER_DELTA}, gs)
    check("le geste passe", porter_terre(gs, J1, tile, eco, NORD, LOIN))
    check("la terre et le registre ont changé de parcelle", _tas(gs) == {LOIN: CREUSER_DELTA}
          and eco.altitude.at_plot(*NORD) == 20.0 and eco.altitude.at_plot(*LOIN) == 35.0)
    check("le trou n'a pas bougé", gs["trous"]["T0"][0][:3] == [*P, CREUSER_DELTA])
    check("somme des altitudes égale", abs(eco.altitude.total() - total) < 1e-9)
    porter_terre(gs, J1, tile, eco, LOIN, P)
    check("reversée dans le trou : plus de trou, plus de tas, plus de clé",
          "trous" not in gs and TT.CLE not in gs
          and all(v == 20.0 for rang in eco.altitude.data for v in rang), gs)

    gs, tile, eco = _monde(10.0)
    _forger(gs, eco, NORD, 37.0)
    total, prises = eco.altitude.total(), []
    while NORD in _tas(gs):
        avant = eco.altitude.at_plot(*NORD)
        porter_terre(gs, J1, tile, eco, NORD, LOIN)
        prises.append(round(avant - eco.altitude.at_plot(*NORD), 9))
    check("un tas de 37 cm part en trois pelletées, puis sort du registre",
          prises == [15.0, 15.0, 7.0] and _tas(gs) == {LOIN: 37.0}, (prises, gs))
    check("somme des altitudes égale, encore", abs(eco.altitude.total() - total) < 1e-9)


def test_combler():
    print("[reboucher un trou]")
    gs, tile, eco = _monde()
    creuser(gs, J1, tile, eco, *P)
    creuser(gs, J1, tile, eco, *P)                       # 20 cm : jusqu'au fond
    _forger(gs, eco, LOIN, 40.0)
    porter_terre(gs, J1, tile, eco, LOIN, P)
    check("un trou de 20 cm, une pelletée : il en reste 5", gs["trous"]["T0"][0][2] == 5.0
          and P not in _tas(gs), gs)
    porter_terre(gs, J1, tile, eco, LOIN, P)
    check("la suivante le ferme, le surplus fait un tas de 10",
          "trous" not in gs and _tas(gs)[P] == 10.0 and eco.altitude.at_plot(*P) == 30.0, gs)
    creuser(gs, J1, tile, eco, *P)
    check("creuser sur ce tas : d'abord lui, puis un trou de 5 cm",
          P not in _tas(gs) and gs["trous"]["T0"][0][:3] == [*P, 5.0], gs)


def test_vivant():
    print("[plantes et graines du tas]")
    gs, tile, eco = _monde()
    creuser(gs, J1, tile, eco, *P)
    dessus, la_bas = tile.add_plant(CAT["tomate"], *NORD), tile.add_plant(CAT["mache"], *LOIN)
    dessus.current_stage = 3
    x, y = NORD[1] * PLOT_CM + 7.0, NORD[0] * PLOT_CM + 9.0
    graine = GrainEnAttente(species="mache", semaine_depot=10, x_cm=x, y_cm=y)
    tile.grains_en_attente = {NORD: [graine]}
    litiere = sum(p.masse for p in eco.litiere[LOIN[0]][LOIN[1]])
    porter_terre(gs, J1, tile, eco, NORD, LOIN)
    check("la plante du tas est déterrée, celle de l'arrivée reste",
          tile.plants == [la_bas] and la_bas.is_alive)
    check("sa matière part avec la terre",
          sum(p.masse for p in eco.litiere[LOIN[0]][LOIN[1]]) > litiere)
    check("la graine suit, à la même place dans sa parcelle",
          tile.grains_en_attente == {LOIN: [graine]} and (graine.x_cm, graine.y_cm)
          == (x + (LOIN[1] - NORD[1]) * PLOT_CM, y + (LOIN[0] - NORD[0]) * PLOT_CM))


def test_refus():
    print("[refus sans Vigueur]")

    def refuse(mots, prepare=None, depuis=NORD, vers=LOIN):
        gs, tile, eco = _monde()
        creuser(gs, J1, tile, eco, *P)
        if prepare:
            prepare(gs, tile, eco)
        photo = lambda: copy.deepcopy((eco.altitude.data, gs["trous"], gs[TT.CLE],
                                       len(tile.plants), gs["vigueur"][J1]["courante"]))
        avant = photo()
        raison = refus_de_porter(gs, tile, eco, depuis, vers)
        fait = porter_terre(gs, J1, tile, eco, depuis, vers)
        return raison is not None and mots in raison and not fait and photo() == avant
    check("pas de tas ici", refuse("plus de tas", depuis=(5, 5)))
    check("un trou n'est pas un tas", refuse("plus de tas", depuis=P))
    check("même parcelle", refuse("déjà", vers=NORD))
    check("sous un bâtiment", refuse(
        "bâtiment", lambda _g, t, _e: setattr(t, "plots_couverts", frozenset((LOIN,)))))
    check("au plus haut du relief", refuse(
        "plus haut", lambda _g, _t, e: e.altitude.set(*LOIN, e.altitude.max_val - 14.0)))
    borne, _ = capacite_coupe("coupe_branches")
    check("un gros tronc sur le tas", refuse("tronc", lambda _g, t, _e: setattr(
        t.add_plant(CAT["pommier"], *NORD).segments[0], "thickness_cm", borne + 0.1)))
    gs, tile, eco = _monde()
    creuser(gs, J1, tile, eco, *P)
    gs["vigueur"][J1]["courante"] = 1.0
    check("trop las : rien ne bouge", not porter_terre(gs, J1, tile, eco, NORD, LOIN)
          and _tas(gs) == {NORD: CREUSER_DELTA} and eco.altitude.at_plot(*NORD) == 35.0)
    check("moins cher que creuser", 0 < COUTS["porter_terre"] < COUTS["creuser"])
    check("ouvert à qui sait creuser, dès le départ", est_debloque(gs, J1, "porter_terre")
          == est_debloque(gs, J1, "creuser") is True)


def _mare():
    gs, tile, eco = _monde(cote=11, soil="sable")
    for p in MARE_FOND:
        eco.altitude.set(*p, ALT_FOND)
        eco.eau_surface.set(*p, 1.2)
    for p in MARE_BERGE:
        eco.altitude.set(*p, ALT_BERGE)
    eco.sources = [(*p, DEBIT_FOND) for p in MARE_FOND] + [(*p, DEBIT_BERGE) for p in MARE_BERGE]
    _forger(gs, eco, (0, 0), 40.0)
    return gs, tile, eco


def test_mare():
    print("[la terre et la mare]")
    gs, tile, eco = _mare()
    centre, sources = MARE_FOND[4], list(eco.sources)
    check("le joueur peut verser dans la mare", porter_terre(gs, J1, tile, eco, (0, 0), centre))
    check("remontée à hauteur de berge, la parcelle n'est plus la mare",
          fond_de_mare(eco) == set(MARE_FOND) - {centre} and _tas(gs)[centre] == 15.0)
    porter_terre(gs, J1, tile, eco, centre, (0, 1))
    check("reprise, le fond retrouve sa nappe", eco.sources == sources, eco.sources)

    def gagne(alt, profondeur):
        """Un trou gagné contre la mare, `alt` = son fond, puis 40 cm de terre à portée."""
        gs, tile, eco = _mare()
        eco.altitude.set(8, 7, alt)
        T.marquer_trou(gs, "T0", 8, 7, profondeur, (0, 0))
        T.marquer_trou(gs, "T0", 2, 2, 5.0, (0, 0))      # un autre, qui doit rester
        T.trou_en(gs, "T0", 8, 7)[5] = True
        return gs, tile, eco
    gs, tile, eco = gagne(0.0, 30.0)
    porter_terre(gs, J1, tile, eco, (0, 0), (8, 7))
    check("au-dessus de l'eau : il quitte la mare, moins profond",
          T.trou_en(gs, "T0", 8, 7) == [8, 7, 15.0, 0, 0, False], gs["trous"])
    T.tick_trous(gs, True)
    check("… et s'effondre de nouveau", T.trou_en(gs, "T0", 8, 7)[2] < 15.0)
    gs, tile, eco = gagne(0.0, 12.0)
    TT.oter(gs, "T0", 0, 0, 38.0)                        # un reste de 2 cm
    porter_terre(gs, J1, tile, eco, (0, 0), (8, 7))
    check("encore sous l'eau : il en fait toujours partie",
          T.trou_en(gs, "T0", 8, 7)[2:] == [10.0, 0, 0, True], gs["trous"])
    gs, tile, eco = gagne(0.0, 12.0)
    porter_terre(gs, J1, tile, eco, (0, 0), (8, 7))
    check("rebouché : il sort du registre, le surplus fait un tas",
          T.trou_en(gs, "T0", 8, 7) is None and _tas(gs)[8, 7] == 3.0, gs)


def test_effondrement():
    print("[le tas s'use, les registres suivent]")
    gs, tile, eco = _monde()
    creuser(gs, J1, tile, eco, *P)
    T.tick_trous(gs, True)
    check("la pluie prend au tas ce que le sol y perd",
          abs(_tas(gs)[NORD] - (eco.altitude.at_plot(*NORD) - 20.0)) < 1e-9
          and _tas(gs)[NORD] < CREUSER_DELTA)
    gs, tile, eco = _monde()
    creuser(gs, J1, tile, eco, *P)
    porter_terre(gs, J1, tile, eco, NORD, LOIN)
    for v in ((2, 3), (4, 3), (3, 2), (3, 4)):
        eco.altitude.set(*v, 40.0)                       # des berges de quoi le refermer
    for _ in range(100):
        if "trous" in gs:
            T.tick_trous(gs, True)
    check("le trou s'est refermé", "trous" not in gs)
    check("éloigné, le tas survit entier à la fermeture du trou", _tas(gs) == {LOIN: 15.0}, gs)


def test_annee():
    """Le vrai tick et le pont. Un sol sans tas ni trou n'est jamais plus haut qu'au départ ; un
    tas le dépasse d'exactement ce que dit le registre, tant que sa parcelle n'a rien donné avant."""
    print("[52 semaines de jeu, graine 42]")
    srv = SimServer()
    srv.cmd_init({"seed": 42, "config": "full", "vigueur_infinie": True})
    gs = srv.engine.game_state
    check("la clé n'est pas au snapshot sans tas",
          TT.CLE not in srv.cmd_snapshot({})["snapshot"] and TT.CLE not in gs)

    def geste(verbe, tuile, p, **params):
        return srv.cmd_action({"verb": verbe, "target": {"tile": tuile, "r": p[0], "c": p[1]},
                               "params": params})["result"]
    check("sans bêche : refusé", not geste("porter_terre", "E", (2, 2), r=5, c=5)["applied"])
    srv.cmd_saisir_outil({"outil": "beche"})
    depart = {t: [rang[:] for rang in e.altitude.data] for t, e in gs["eco"].items()}
    for tuile in ("E", "SE", "SO"):
        geste("creuser", tuile, (2, 2))
    r, c = gs[TT.CLE]["E"][0][:2]
    fait = geste("porter_terre", "E", (r, c), r=7, c=2)
    check("le pont porte la terre", fait["applied"] and fait["cost"] > 0.0
          and srv.cmd_snapshot({})["snapshot"][TT.CLE]["E"] == [[7, 2, fait_cm(gs)]], fait)
    vide = geste("porter_terre", "E", (r, c), r=7, c=3)
    check("plus de tas : le refus remonte en clair, sans Vigueur",
          not vide["applied"] and vide["cost"] == 0.0 and "plus de tas" in vide["message"], vide)
    check("arrivée hors tuile ou absente : refusée",
          not geste("porter_terre", "E", (7, 2), r=99, c=0)["applied"]
          and not geste("porter_terre", "E", (7, 2))["applied"])
    ecart = somme = 0.0
    for _ in range(52):
        srv.cmd_step_week({})
        for tuile, eco in gs["eco"].items():
            tas = {(a, b): cm for a, b, cm in gs.get(TT.CLE, {}).get(tuile, ())}
            creux = {(t[0], t[1]): t[2] for t in gs.get("trous", {}).get(tuile, ())}
            delta = {(i, j): eco.altitude.data[i][j] - depart[tuile][i][j]
                     for i in range(eco.rows) for j in range(eco.cols)}
            somme = max(somme, abs(sum(delta.values())))
            ecart = max([ecart] + [abs(delta[p] - cm) for p, cm in tas.items()]
                        + [abs(delta[p] + cm) for p, cm in creux.items()]
                        + [d - TT.FERME_CM for p, d in delta.items() if p not in tas])
    check("chaque semaine, tas et trous du registre sont ceux du relief", ecart < 1e-6, ecart)
    check("chaque semaine, la terre de chaque tuile est la même", somme < 1e-6, somme)


def fait_cm(gs):
    return round(gs[TT.CLE]["E"][0][2], 1)


if __name__ == "__main__":
    for test in (test_pelletee, test_combler, test_vivant, test_refus, test_mare,
                 test_effondrement, test_annee):
        test()
    rates = [n for n, ok in _results if not ok]
    print(f"\n{len(_results) - len(rates)}/{len(_results)}" + (f" — ÉCHECS : {rates}" if rates else ""))
    sys.exit(1 if rates else 0)
