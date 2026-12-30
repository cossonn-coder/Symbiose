"""
SYMBIOSE — tests/test_graines_vivaces.py
Les graines des vivaces et leurs places (`sim/releve.py`, sprint RELÈVE DES VIVACES, EX-40) :
  A. Qui et quand : quinze vivaces, à l'âge de leurs premières graines ; la violette sans insecte.
  B. Où           : le clair compte à la chute puis à la levée ; trois graines au plus par parcelle.
  C. Voisines     : l'allée perd la graine, la tuile d'en face la garde ; l'ordre des tuiles ne
                    décide rien, dans un vrai jardin compris.
  D. Terre lasse  : un pied installé de thym ne sent plus celle de son espèce, mais toujours le noyer.
  E. Journal      : une levée se lit comme une reproduction (carnet, maîtrise).
  F. Ouverture    : trois pieds des sept vivaces, et les trèfles au clair.

Lancement (depuis data/code/) : python3 -m tests.test_graines_vivaces
"""

import sys
from collections import Counter

from fields import init_eco
from fields.ecofields.allelopathie import allelopathie_sentie
from fields.seedbank import GRAINS_SAUVAGES_MAX_PLOT, grain_sauvage
from fields.sous_sol import sous_sol_du_monde
from plants import PERENNIAL_CATALOGUE, PLANT_CATALOGUE
from sim import releve
from sim.engine import Engine
from sim.engine.decompo import feconder
from sim.evenements import _evenements, evenements
from sim.monde_complet import TREFLES_AU_CLAIR
from sim.succession import succession
from tools.simserver.server import SimServer
from world import Tile

CAT = {**PLANT_CATALOGUE, **PERENNIAL_CATALOGUE}
N = 10                      # parcelles de côté
ENTREE_FACE = N * 50 + 50   # abscisse de la tuile d'en face, après l'allée, cm
AUTOMNE = 52 + 39           # la semaine des graines, deuxième année
_results = []


def check(nom, cond, detail=""):
    _results.append((nom, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {nom}" + (f" — {detail}" if detail else ""))


def _monde(origines=(0,), seed=42):
    """Des tuiles alignées, claires et nues ; `origines` = leurs abscisses, cm."""
    gs = {"tiles": [], "eco": {}, "scores": {}, "current_player": "joueur_1", "week": 1, "log": [],
          "seed": seed}
    for i, x in enumerate(origines):
        gs["tiles"].append(Tile(tile_id=f"T{i}", soil_type="terre", grid_rows=N, grid_cols=N,
                                origin_x_cm=float(x), origin_y_cm=0.0))
        gs["eco"][f"T{i}"] = init_eco(f"T{i}", N, N, humidite=1.2, fertilite=1.2, microbiome=0.4)
    return Engine(gs)


def _mere(tile, cle, r=5, c=5, age=2.0, fec=1.0):
    p = tile.add_plant(CAT[cle], r, c)
    p.current_stage = len(CAT[cle].growth_stages) - 1
    p.age_years, p.fecondation = age, fec
    return p


def _semer(eng, semaine=AUTOMNE):
    """La semaine des graines, seule : toutes les tuiles, puis les voisines."""
    for t in eng.tiles:
        eng._reproduction(t, eng._eco(t), semaine)
    releve.semer_en_face(eng.game_state)


def _graines(eng):
    return Counter((t.tile_id, g.species) for t in eng.tiles
                   for lot in t.grains_en_attente.values() for g in lot)


def _clair(eco, valeur):
    eco.clair = [[valeur] * eco.cols for _ in range(eco.rows)]


def _seme(cle, age, clair=1.0, fec=1.0, meres=((5, 5),)):
    """Les graines gardées par une tuile de clair `clair`, une mère par place."""
    eng = _monde()
    _clair(eng._eco(eng.tiles[0]), clair)
    for r, c in meres:
        _mere(eng.tiles[0], cle, r, c, age, fec)
    _semer(eng)
    return sum(_graines(eng).values())


def test_qui_et_quand():
    print("\n[A] qui et quand")
    qui = {k for k, cls in CAT.items() if releve.seme_ses_graines(cls)}
    attendues = {"trefle", "achillee", "thym", "lavande", "menthe", "consoude", "ortie", "myrtille",
                 "bambou", "violette", "lierre", "jasmin", "armoise", "sphaigne", "drosera"}
    check("les quinze vivaces qui n'ont pas d'autre relève", attendues <= qui,
          str(sorted(qui ^ attendues)))
    check("ni arbre, ni fruitier, ni espèce de la réserve du sol",
          not qui & {"chene", "fraisier", "framboisier", "plantain", "minette", "tomate"})
    check("une armoise de six mois ne sème pas", _seme("armoise", 0.5) == 0)
    n = _seme("armoise", 2.0)
    check("une armoise de deux ans sème", n > 0, f"{n} graines")
    jeunes = [k for k in sorted(attendues) if _seme(k, 0.7, fec=1.0)]
    check("levée au printemps, aucune ne sème dès le premier automne", not jeunes, str(jeunes))
    check("sans fleur fécondée, pas de graine", _seme("trefle", 1.5, fec=0.0) == 0)
    # Une vivace ne pose plus de jeune tout fait en automne.
    eng = _monde()
    _mere(eng.tiles[0], "trefle", age=1.5)
    _semer(eng)
    check("plus de recrue directe : rien que des graines",
          len(eng.tiles[0].plants) == 1 and _graines(eng)["T0", "trefle"] > 0)
    # Violette : la moitié des graines vient de fleurs fermées, sans insecte.
    parts = {}
    for cle in ("violette", "consoude"):
        p = _mere(_monde().tiles[0], cle)
        p.genes = {}
        p.pollen_recu = 0.0
        parts[cle] = feconder(p)
    check("violette sans insecte : la moitié des graines", parts["violette"] >= 0.5
          and parts["consoude"] < 0.2, str(parts))


def test_ou():
    print("\n[B] où")
    check("thym : au clair, ses graines restent ; à l'ombre, aucune",
          _seme("thym", 2.0) > 0 and _seme("thym", 2.0, clair=0.2) == 0)
    check("menthe : l'ombre n'arrête pas la graine à la chute", _seme("menthe", 2.0, clair=0.2) > 0)
    # Seuils de clair (tronçon 08) : une sur deux à la limite d'Ellenberg, rien au fond du sous-bois.
    eco = _monde().game_state["eco"]["T0"]
    limites = {"trefle": 0.4, "achillee": 0.4, "thym": 0.4, "lavande": 0.4, "armoise": 0.3}
    chances = {}
    for cle, limite in limites.items():
        for part in (0.19, limite, limite + 0.1):
            _clair(eco, part)
            chances[cle, part] = releve.chance_de_prendre(CAT[cle], eco, 5, 5)
    check("à 40 % du plein jour (armoise 30 %), une graine sur deux ; à 10 points de plus, toutes",
          all(abs(chances[k, x] - 0.5) < 1e-9 and chances[k, x + 0.1] > 0.999
              for k, x in limites.items()), str(chances))
    check("à 19 % (le jardin moyen de l'an 10), aucune des cinq",
          not any(chances[k, 0.19] for k in limites))
    # La lumière compte une deuxième fois, à la levée : même graine, même terre, deux lumières.
    levees = {}
    for lum in (1.0, 0.15):
        eng = _monde()
        t, eco = eng.tiles[0], eng._eco(eng.tiles[0])
        eco.lumiere.fill(lum)
        eco.temperature_sol.fill(CAT["thym"].t_germ_opt)
        for r in range(N):
            for c in range(N):
                t.grains_en_attente[r, c] = [grain_sauvage(CAT["thym"], {}, {}, releve.ORIGINE, 39,
                                                           None, None)]
        for semaine in range(53, 65):
            succession(eng.game_state, t, eco, semaine)
        levees[lum] = sum(p.plant_class is CAT["thym"] for p in t.plants)
    check("une graine de thym déjà en terre ne lève presque pas à l'ombre",
          levees[1.0] > 20 and levees[0.15] <= levees[1.0] / 10, f"{levees} levées sur 100, douze semaines")
    eng = _monde()
    for r in range(3, 8):
        for c in range(3, 8):
            _mere(eng.tiles[0], "trefle", r, c)
    _semer(eng)
    lots = [len(lot) for lot in eng.tiles[0].grains_en_attente.values()]
    check("trois graines sauvages au plus par parcelle", max(lots) == GRAINS_SAUVAGES_MAX_PLOT,
          f"{sum(lots)} graines")
    check("chacune garde ses gènes et attend le printemps",
          all(g.genes and g.levee_des == 105 and g.x_cm is None and g.origine == "mere"
              for lot in eng.tiles[0].grains_en_attente.values() for g in lot))


def _jardin(sens, origines):
    eng = _monde(origines)
    for i, t in enumerate(eng.tiles):
        for r in range(1, N, 2):
            for c in (0, 2, N - 3, N - 1):
                _mere(t, ("trefle", "menthe", "achillee", "ortie")[(r // 2 + c + i) % 4], r, c, 1.6)
    if sens < 0:
        eng.game_state["tiles"].reverse()
    return eng


def _etat(eng):
    return sorted((t.tile_id, rc, [(g.species, g.origine, sorted(g.genes.items())) for g in lot])
                  for t in eng.tiles for rc, lot in t.grains_en_attente.items() if lot)


def test_voisines():
    print("\n[C] voisines")
    recues = {}
    for cas, origines in (("en face", (0, ENTREE_FACE)), ("loin", (0, 2000))):
        eng = _monde(origines)
        for r in range(N):
            _mere(eng.tiles[0], "trefle", r, N - 1)
        _semer(eng)
        recues[cas] = _graines(eng)["T1", "trefle"], _graines(eng)["T0", "trefle"]
    check("au bord, des graines passent l'allée et attendent en face", recues["en face"][0] > 0,
          str(recues))
    check("sans voisine, elles sont perdues ; chez elle, rien ne change",
          recues["loin"][0] == 0 and recues["loin"][1] == recues["en face"][1])
    eng = _monde((0, ENTREE_FACE))
    _clair(eng._eco(eng.tiles[1]), 0.2)
    for r in range(N):
        _mere(eng.tiles[0], "trefle", r, N - 1)
    _semer(eng)
    check("en face, c'est le clair d'en face qui compte", _graines(eng)["T1", "trefle"] == 0)
    origines = (0, ENTREE_FACE, 2 * ENTREE_FACE)
    vus = []
    for sens in (1, -1):
        eng = _jardin(sens, origines)
        _semer(eng)
        vus.append(_etat(eng))
    check("graines seules, tuiles renversées : les mêmes, au bit près", vus[0] == vus[1],
          f"{sum(len(l) for *_, l in vus[0])} graines")
    jardins = []
    for sens in (1, -1):
        eng = _jardin(sens, origines)
        levees = 0
        for _ in range(74):                       # un automne, un hiver, un printemps
            levees += sum("Reproduction" in l for l in eng.tick_semaine())
            eng.game_state["log"].clear()
        jardins.append((levees, _etat(eng), sorted((t.tile_id, p.name, p.x_cm, p.y_cm, p.vitalite)
                                                   for t in eng.tiles for p in t.plants)))
    check("jardin entier, un an et demi, tuiles renversées : le même, au bit près",
          jardins[0] == jardins[1], f"{jardins[0][0]} levées, {len(jardins[0][2])} plantes")
    check("il y avait des levées", jardins[0][0] > 0)


def test_terre_lasse():
    print("\n[D] terre lasse")
    lues = {}
    for cle, age in (("thym", 3.0), ("thym", 0.5), ("consoude", 3.0)):
        for terre in ("nue", "lasse", "noyer"):
            eng = _monde()
            eco = eng._eco(eng.tiles[0])
            p = _mere(eng.tiles[0], cle, age=age)
            if terre == "lasse":
                eco.autotox.fill(1.0)
                eco.autotox_espece = [[CAT[cle]] * N for _ in range(N)]
            if terre == "noyer":                  # ce que le noyer laisse dans la terre
                eco.allelopathie.fill(0.8)
            sous_sol_du_monde(eng.game_state)
            lues[cle, age, terre] = allelopathie_sentie(p, eco)
    check("un thym installé ne sent plus la terre lassée par le thym", lues["thym", 3.0, "lasse"]
          == lues["thym", 3.0, "nue"] == 0.0)
    check("un jeune thym la sent", lues["thym", 0.5, "lasse"] > 0.4, f"{lues['thym', 0.5, 'lasse']:.2f}")
    check("un thym installé sent toujours le noyer", lues["thym", 3.0, "noyer"] > 0.3
          and lues["thym", 3.0, "noyer"] == lues["thym", 0.5, "noyer"], f"{lues['thym', 3.0, 'noyer']:.2f}")
    check("les autres espèces la sentent à tout âge", lues["consoude", 3.0, "lasse"] > 0.4)
    check("elles sont quatre", {k for k, c in CAT.items() if not c.lasse_adulte}
          == {"thym", "lavande", "menthe", "armoise"})


def test_journal():
    print("\n[E] journal")
    eng = _monde()
    p = _mere(eng.tiles[0], "thym")
    for F, mot in ((0.5, "auto"), (0.0, "biparental")):
        log = ["[T0]", releve.ligne_de_levee(p, F, 0.123)]
        check(f"une levée {mot} se lit comme une reproduction",
              [(e.kind, e.espece, e.pos, e.cause) for e in evenements(log)]
              == [("reproduction", "thym", (5, 5), mot)]
              and list(_evenements(log)) == [("repro", "T0", (5, 5), ("thym", mot))])


def test_ouverture():
    print("\n[F] ouverture")
    for graine in (42, 7, 2026):
        serveur = SimServer()
        assert serveur.cmd_init({"config": "full", "seed": graine})["ok"]
        gs = serveur.engine.game_state
        vus = Counter(p.plant_class for t in gs["tiles"] for p in t.plants if p.is_alive)
        sept = {k: vus[CAT[k]] for k in ("thym", "lavande", "armoise", "menthe", "consoude",
                                         "violette", "fraisier")}
        check(f"graine {graine} : trois pieds des sept vivaces", min(sept.values()) >= 3, str(sept))
        trefles = {(t.tile_id, *p.position) for t in gs["tiles"] for p in t.plants
                   if p.plant_class is CAT["trefle"]}
        check(f"graine {graine} : cinq trèfles, dont trois rouverts au clair", len(trefles) == 5
              and set(TREFLES_AU_CLAIR.values()) <= trefles and not set(TREFLES_AU_CLAIR) & trefles)


if __name__ == "__main__":
    for test in (test_qui_et_quand, test_ou, test_voisines, test_terre_lasse, test_journal,
                 test_ouverture):
        test()
    rates = [n for n, ok in _results if not ok]
    print(f"\n[graines des vivaces] {len(_results) - len(rates)}/{len(_results)} — "
          f"{'PASS' if not rates else 'FAIL : ' + ' ; '.join(rates)}")
    sys.exit(1 if rates else 0)
