"""
SYMBIOSE — tests/test_trou_beche.py
Le TROU DE BÊCHE (petits correctifs ④). Règle : `docs/champs/sol/conception_trou_de_beche.md`.

  - le geste : la terre change de parcelle, les plantes et les graines avec elle ;
  - les refus : gros tronc, fond atteint, aucune place, et la Vigueur reste entière ;
  - l'effondrement : l'eau comble, la terre de la tuile ne change pas, le sec ne fait rien ;
  - les voix : une note au carnet quand le trou s'est refermé.

Usage (depuis data/code/) :
  python3 -m tests.test_trou_beche
"""
import copy
import random
import sys

from constants import PLOT_CM
from fields import init_eco
from fields.ecofields.constants import CREUSER_DELTA, SEUIL_FLAQUE
from fields.seedbank import GrainEnAttente
from plants import PLANT_CATALOGUE, PERENNIAL_CATALOGUE
from sim import carnet, journal as J, maitrise as M, trous as T, vigueur as V
from sim.actions import creuser
from sim.coup_de_beche import refus_de_creuser
from sim.effects import deposer_mort
from sim.engine import Engine
from sim.outils import capacite_coupe
from tools.simserver.server import SimServer
from world import Tile

J1 = "j1"
CAT = {**PLANT_CATALOGUE, **PERENNIAL_CATALOGUE}
P = (3, 3)
NORD, SUD, OUEST, EST = [(P[0] + a, P[1] + b) for a, b in T.COTES]
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {name}" + (f" — {detail}" if detail and not cond else ""))


def _monde(alt=20.0):
    tile = Tile(tile_id="T0", soil_type="argile", grid_rows=8, grid_cols=8)
    eco = init_eco("T0", 8, 8, humidite=1.5, fertilite=1.0, microbiome=1.0)
    eco.altitude.fill(alt)
    gs = {"tiles": [tile], "eco": {"T0": eco}, "scores": {}, "current_player": J1,
          "week": 20, "log": [], "seed": 42}
    V.ensure_player(gs, J1)["courante"] = 100.0
    return gs, tile, eco


def _litiere(eco, rc) -> float:
    return sum(p.masse for p in eco.litiere[rc[0]][rc[1]])


def test_terre():
    print("[la terre change de place]")
    gs, tile, eco = _monde()
    total = eco.altitude.total()
    check("le geste passe", creuser(gs, J1, tile, eco, *P))
    check("à égalité, le tas va au nord, d'autant", eco.altitude.at_plot(*P) == 20 - CREUSER_DELTA
          and eco.altitude.at_plot(*NORD) == 20 + CREUSER_DELTA)
    check("somme des altitudes égale", abs(eco.altitude.total() - total) < 1e-9)
    check("registre : parcelle, profondeur, tas",
          gs["trous"] == {"T0": [[*P, CREUSER_DELTA, *NORD, False]]}, gs["trous"])
    creuser(gs, J1, tile, eco, *P)
    check("deuxième coup : 5 cm seulement restaient, le tas passe à la voisine la plus basse",
          gs["trous"] == {"T0": [[*P, 20.0, *SUD, False]]} and eco.altitude.at_plot(*SUD) == 25.0
          and abs(eco.altitude.total() - total) < 1e-9, gs["trous"])

    gs, tile, eco = _monde()
    eco.altitude.set(*EST, 12.0)
    tile.add_plant(CAT["mache"], *EST)
    eco.altitude.set(*OUEST, 18.0)
    creuser(gs, J1, tile, eco, *P)
    check("sans plante d'abord, puis la plus basse", gs["trous"]["T0"][0][3:5] == [*OUEST])
    gs, tile, eco = _monde()
    tile.plots_couverts = frozenset((P,))
    creuser(gs, J1, tile, eco, *SUD)                     # son tas ne va pas en P
    tile.plots_couverts = frozenset((NORD, OUEST))
    check("le trou du sud est ouvert, P n'a pas reçu sa terre", T.est_un_trou(gs, "T0", *SUD)
          and eco.altitude.at_plot(*P) == 20.0)
    creuser(gs, J1, tile, eco, *P)
    check("jamais sous un bâtiment ni dans un trou", gs["trous"]["T0"][1][3:5] == [*EST])


def test_vivant():
    print("[plantes et graines]")
    gs, tile, eco = _monde()
    vive, morte = tile.add_plant(CAT["tomate"], *P), tile.add_plant(CAT["pommier"], *P)
    vive.current_stage = 3
    morte.age_years = 1.0
    morte.vitalite = 0.0
    deposer_mort(morte, eco)
    morte.bois_restant = 2.0
    voisine = tile.add_plant(CAT["mache"], *NORD)
    for rc in (SUD, OUEST, EST):           # seule issue : le nord, planté
        tile.plots_couverts |= {rc}
    x, y = P[1] * PLOT_CM + 7.0, P[0] * PLOT_CM + 9.0
    jeune = GrainEnAttente(species="mache", semaine_depot=10, x_cm=x, y_cm=y)
    tile.grains_en_attente = {P: [jeune, GrainEnAttente(species="mache", semaine_depot=12)],
                              NORD: [GrainEnAttente(species="tomate", semaine_depot=11)]}
    avant, avant_trou = _litiere(eco, NORD), _litiere(eco, P)
    check("le geste passe", creuser(gs, J1, tile, eco, *P))
    check("plus aucune plante de pied dans la parcelle, ni squelette", tile.plants == [voisine])
    check("la voisine garde la sienne", voisine.is_alive)
    check("leur matière est sur le tas, bois compris, rien dans le trou",
          _litiere(eco, NORD) > avant + 2.0 and _litiere(eco, P) == avant_trou)
    check("les graines suivent la terre, la plus ancienne devant",
          P not in tile.grains_en_attente
          and [g.semaine_depot for g in tile.grains_en_attente[NORD]] == [10, 11, 12])
    check("… à la même place dans leur parcelle", (jeune.x_cm, jeune.y_cm) == (x, y - PLOT_CM))


def test_refus():
    print("[refus sans Vigueur]")
    borne, _ = capacite_coupe("coupe_branches")

    def refuse(prepare, p=P):
        gs, tile, eco = _monde()
        prepare(gs, tile, eco)
        avant = copy.deepcopy((eco.altitude.data, gs.get("trous"), len(tile.plants)))
        raison = refus_de_creuser(gs, tile, eco, *p)
        fait = creuser(gs, J1, tile, eco, *p)
        return (raison is not None and not fait and gs["vigueur"][J1]["courante"] == 100.0
                and avant == (eco.altitude.data, gs.get("trous"), len(tile.plants)))

    def tronc(cm):
        def pose(_gs, tile, _eco):
            tile.add_plant(CAT["pommier"], *P).segments[0].thickness_cm = cm
        return pose
    check("un tronc plus gros que le coupe-branches arrête la bêche", refuse(tronc(borne + 0.1)))
    check("à la borne, elle passe", not refuse(tronc(borne)))
    ailleurs = [(r, c) for r in range(8) for c in range(8) if (r, c) != P]
    check("aucune parcelle libre dans la tuile", refuse(
        lambda _g, t, _e: setattr(t, "plots_couverts", frozenset(ailleurs))))
    check("toutes au plus haut du relief : la terre serait perdue", refuse(
        lambda _g, _t, e: [e.altitude.set(*v, e.altitude.max_val) for v in ailleurs]))
    check("fond atteint", refuse(lambda _g, _t, e: e.altitude.set(*P, 0.5)))
    gs, tile, eco = _monde()
    gs["vigueur"][J1]["courante"] = 1.0
    check("trop las : rien ne bouge", not creuser(gs, J1, tile, eco, *P)
          and eco.altitude.at_plot(*P) == 20.0 and "trous" not in gs)


def test_effondrement():
    print("[l'eau rebouche]")
    gs, tile, eco = _monde()
    creuser(gs, J1, tile, eco, *P)
    total, avant = eco.altitude.total(), copy.deepcopy((eco.altitude.data, gs["trous"]))
    check("semaine sèche : rien ne bouge", T.tick_trous(gs, False) == []
          and avant == (eco.altitude.data, gs["trous"]))
    T.tick_trous(gs, True)
    baisse = {v: h - eco.altitude.at_plot(*v) for v, h in
              ((NORD, 35.0), (SUD, 20.0), (OUEST, 20.0), (EST, 20.0))}
    check("une averse : le trou monte de ce que ses quatre berges perdent",
          abs(sum(baisse.values()) - T.GLISSE_CM) < 1e-9
          and abs(gs["trous"]["T0"][0][2] - (CREUSER_DELTA - T.GLISSE_CM)) < 1e-9)
    check("le tas donne le plus", baisse[NORD] > 1.9 * baisse[SUD] > 0.0, baisse)
    fond = eco.altitude.at_plot(*P)
    eco.eau_surface.set(*P, SEUIL_FLAQUE + 0.01)
    T.tick_trous(gs, False)
    check("de l'eau dans le trou suffit", eco.altitude.at_plot(*P) > fond)
    eco.couverture_sol.fill(1.0)
    fond = eco.altitude.at_plot(*P)
    T.tick_trous(gs, True)
    check("des berges couvertes tiennent",
          abs(eco.altitude.at_plot(*P) - fond - T.GLISSE_CM * (1 - T.TENUE_COUVERT)) < 1e-9)
    eco.couverture_sol.fill(0.0)
    lignes, semaines = [], 0
    while "trous" in gs and semaines < 200:
        lignes += T.tick_trous(gs, True)
        semaines += 1
    check("refermé, il sort du registre et la clé disparaît", "trous" not in gs, semaines)
    check("une ligne, une fois, que le carnet sait relire",
          [T.lire_referme(li) for li in lignes] == [("T0", P)], lignes)
    check("la terre de la tuile n'a pas changé", abs(eco.altitude.total() - total) < 1e-9)

    gs, tile, eco = _monde()
    for v in (NORD, SUD, OUEST, EST):
        eco.altitude.set(*v, 5.0)
    eco.altitude.set(*P, 40.0)
    creuser(gs, J1, tile, eco, *P)
    T.tick_trous(gs, True)
    check("aucune berge plus haute : rien ne tombe", gs["trous"]["T0"][0][2] == CREUSER_DELTA)


def test_ordre():
    print("[l'ordre des trous ne décide rien, la terre se conserve]")
    finals = []
    for melange in (0, 1, 2):
        gs, tile, eco = _monde()
        for r in range(8):
            for c in range(8):
                eco.altitude.set(r, c, 15.0 + (r * 7 + c * 5) % 20)
        for p in ((3, 3), (3, 4), (4, 3), (5, 5), (4, 4)):
            creuser(gs, J1, tile, eco, *p)
            V.ensure_player(gs, J1)["courante"] = 100.0
        random.Random(melange).shuffle(gs["trous"]["T0"])
        total = eco.altitude.total()
        ouvert = sum(t[2] for t in gs["trous"]["T0"])
        creux = [tuple(t[:2]) for t in gs["trous"]["T0"]]
        niveau = sum(eco.altitude.at_plot(*p) for p in creux)
        for _ in range(8):
            T.tick_trous(gs, True)
        check("terre conservée", abs(eco.altitude.total() - total) < 1e-9)
        reste = sum(t[2] for t in gs["trous"]["T0"])
        check("ce que la mare perd en profondeur, elle l'a gagné en hauteur", len(creux)
              == len(gs["trous"]["T0"]) and abs(ouvert - reste - sum(
                  eco.altitude.at_plot(*p) for p in creux) + niveau) < 1e-9)
        finals.append([[round(v, 9) for v in rang] for rang in eco.altitude.data])
    check("même relief quel que soit l'ordre", finals[0] == finals[1] == finals[2])


def test_annee():
    """Le vrai tick, un an, dans un monde de jeu ; puis un monde où l'on n'a rien creusé."""
    print("[52 semaines de jeu]")
    srv = SimServer()
    srv.cmd_init({"seed": 42, "config": "full", "vigueur_infinie": True})
    gs = srv.engine.game_state
    srv.cmd_saisir_outil({"outil": "beche"})
    totaux = {t: e.altitude.total() for t, e in gs["eco"].items()}
    for tuile in ("E", "SE", "SO"):
        fait = srv.cmd_action({"verb": "creuser", "target": {"tile": tuile, "r": 2, "c": 2},
                               "params": {}})["result"]
        check(f"creuser en {tuile}", fait["applied"], fait["message"])
    plein = srv.cmd_action({"verb": "creuser", "target": {"tile": "E", "r": 2, "c": 2},
                            "params": {}})["result"]
    for _ in range(3):
        plein = srv.cmd_action({"verb": "creuser", "target": {"tile": "E", "r": 2, "c": 2},
                                "params": {}})["result"]
    check("au fond, le refus remonte en clair", not plein["applied"] and plein["cost"] == 0.0
          and "plus bas" in plein["message"], plein)
    centre = [srv.cmd_action({"verb": "creuser", "target": {"tile": "SO", "r": r, "c": c},
                              "params": {}})["result"]
              for r, c in ((5, 4), (4, 5), (5, 6), (6, 5), (5, 5), (5, 5))][-1]   # son tas d'abord
    check("terre portée plus loin : le message le dit", centre["applied"]
          and "plus loin" in centre["message"], centre["message"])
    profondeur = sum(x[2] for v in gs["trous"].values() for x in v)
    ecart = 0.0
    for _ in range(52):
        srv.cmd_step_week({})
        ecart = max(ecart, *(abs(e.altitude.total() - totaux[t]) for t, e in gs["eco"].items()))
    check("somme des altitudes égale chaque semaine", ecart < 1e-6, ecart)
    check("l'eau a comblé", sum(x[2] for v in gs.get("trous", {}).values() for x in v) < profondeur)

    reliefs = []
    for vide in (False, True):
        tile = Tile(tile_id="T0", soil_type="terre")
        eco = init_eco("T0", tile.grid_rows, tile.grid_cols, humidite=1.5, fertilite=1.0,
                       microbiome=0.3)
        monde = {"tiles": [tile], "eco": {"T0": eco}, "seed": 42}
        if vide:                       # une clé présente mais sans trou n'y change rien
            monde["trous"] = {}
        moteur = Engine(monde)
        for _ in range(12):
            moteur.tick_semaine()
        reliefs.append((eco.altitude.data, monde["log"], "trous" in monde))
    check("sans trou, le monde est le même et la clé n'y est pas",
          reliefs[0] == reliefs[1] and not reliefs[0][2])


def test_voix():
    print("[carnet]")
    gs, _, _ = _monde()
    J.consigner(gs, J1, [T.ligne_referme("T0", *P)], 21)
    note = carnet.carnet_lire(gs, J1)[-1]
    check("descriptif : le trou n'est plus là, sans la cause", note["concept"] == "eau"
          and "n'est plus là" in note["texte"] and "pluie" not in note["texte"], note)
    M.ensure_player_maitrise(gs, J1)["objets"]["eau"] = {"palier": 3, "preuves": 0}
    check("interprétatif : l'eau et les berges",
          "pluie" in carnet.carnet_lire(gs, J1)[-1]["texte"])


if __name__ == "__main__":
    for test in (test_terre, test_vivant, test_refus, test_effondrement, test_ordre, test_annee,
                 test_voix):
        test()
    rates = [n for n, ok in _results if not ok]
    print(f"\n{len(_results) - len(rates)}/{len(_results)}" + (f" — ÉCHECS : {rates}" if rates else ""))
    sys.exit(1 if rates else 0)
