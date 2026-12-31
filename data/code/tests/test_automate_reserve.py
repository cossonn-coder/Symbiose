"""
SYMBIOSE — tests/test_automate_reserve.py
RÉCOLTE GARDÉE ③ (D137) : l'automate cueille, mange, sèche, prend des graines, composte.

  1. Un an sur une tuile généreuse, avec bac : chaque geste apparaît au journal, en LIBRE
     (qui ne mange pas) et en BRIDE ; aucune récolte vide ; deux passes identiques.
  2. Sans bac : une seule impasse tant que rien ne change ; un bac posé, tout part au compost.
  3. Règles une à une : ordre des bouchées, organe toxique, ce qui sèche, une graine à la fois.
  4. Budget : le prix réel, et ce qu'on peut payer quand la Vigueur est courte.
  5. Comptes : objectif en pièces, carotte cueillie ≠ morte (journal et chronique), trèfle à
     quatre feuilles laissé, effort du joueur intact.
  6. Un an du vrai monde (smoke, par le pont), avec et sans bac.

Lancement (depuis data/code) :  python3 -m tests.test_automate_reserve
"""
import contextlib
import json
import sys
from collections import Counter
from types import SimpleNamespace

from fields import init_eco
from fields.ecofields import Structure
from plants import PERENNIAL_CATALOGUE, PLANT_CATALOGUE
from plants.base import Fruit
from sim import reserve, vigueur as V
from sim.actions import reserve_gestes as G
from sim.maitrise import ensure_player_maitrise
from sim.quatre_feuilles import est_quatre_feuilles
from sim.recolte_fiches import FICHES
from sim.seeds import PlayerSeedBank, Seed
from tools.jardinier_auto import (BRIDE, LIBRE, JardinierAutomate, Objectif, ajouter_objectif,
                                  marquer_jardin_cultive)
from tools.jardinier_auto import reserve_auto as RA
from tools.jardinier_auto.execution import executer
from tools.jardinier_auto.objectifs import est_accompli, progression
from tools.jardinier_auto.proposition import Plan
from tools.jardinier_auto.trace import journal
from tools.simserver.chronique import Chronique
from tools.simserver.server import SimServer
from world import Tile

J = "joueur_1"
CATALOGUE = {**PLANT_CATALOGUE, **PERENNIAL_CATALOGUE}
_results: list[tuple[str, bool]] = []


def check(nom, cond, detail=""):
    _results.append((nom, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {nom}" + (f" — {detail}" if detail else ""))


# --- Un petit monde : une tuile, sans le tick écologique -----------------------------
def _monde(plantes=(), bac=True, palier=5, courante=100.0, semaine=8):
    """Une tuile, ses `plantes` mûres et cultivées. `palier` : celui de « récolte »."""
    tile = Tile(tile_id="T0", soil_type="terre")
    eco = init_eco("T0", tile.grid_rows, tile.grid_cols, humidite=1.8, fertilite=3.0,
                   microbiome=3.0)
    eco.paillage.fill(0.6)               # rien d'autre à soigner que la récolte
    eco.structure_sol.fill(0.8)
    gs = {"tiles": [tile], "current_player": J, "week": semaine, "log": [], "seed": 42,
          "eco": {"T0": eco}, "player_seed_bank": PlayerSeedBank()}
    if bac:
        _poser_bac(gs)
    V.ensure_corps(gs, J)
    V.ensure_player(gs, J)["courante"] = courante
    ensure_player_maitrise(gs, J)["objets"]["récolte"] = {"palier": palier, "preuves": 0}
    for i, cle in enumerate(plantes):
        p = tile.add_plant(CATALOGUE[cle], 2, 1 + i)
        p.current_stage = len(CATALOGUE[cle].growth_stages) - 1
        p.floraison = 1.0
    engine = SimpleNamespace(tiles=[tile], game_state=gs, week=semaine, _eco=lambda t: eco)
    marquer_jardin_cultive(engine, J)
    _regarnir(engine)
    return engine


def _poser_bac(gs):
    gs["eco"]["T0"].structures.append(Structure(kind="bac", plot=(0, 0)))


def _regarnir(engine):
    """Trente fruits mûrs par pied ; dix fois plus de noix, trop pour un seul mangeur."""
    for p in engine.tiles[0].plants:
        if FICHES[_cle(p)].organe == "fruit":
            p.fruits = [Fruit(0, 1.0, 0.05, 300 if _cle(p) == "noyer" else 30)]


def _cle(plant):
    return next(c for c, cls in CATALOGUE.items() if cls is plant.plant_class)


def _semaine_passe(engine):
    """Ce que le tick fait à la couche joueur : la réserve vieillit, la Vigueur revient."""
    gs = engine.game_state
    if reserve.CLE in gs:
        reserve.tick_reserve(gs)
    V.tick_player_vigueur(gs)
    gs["week"] += 1
    engine.week = gs["week"]


def _lot(gs, espece, nombre=1, **champs):
    """Un lot posé à la main sur l'étagère."""
    semaine = gs["week"]
    return reserve.ajouter(gs, J, {
        "espece": espece, "organe": FICHES[espece].organe, "etat": reserve.FRAIS,
        "pied": ("T0", 100.0 + len(reserve.lots(gs, J)), 100.0), "semaine": semaine,
        "depuis": semaine, "nombre": nombre, "nourrit": 2.0, "gout": 0.0, "masse": 0.05,
        "graines": [], **champs})


def _gestes(gs, verbe=None):
    return [e for e in journal(gs) if e["categorie"] == "geste"
            and (verbe is None or e["geste"] == verbe)]


def _impasses(gs):
    return [e for e in journal(gs) if e.get("cause") == "sans_bac"]


def _tenir(engine, profil=LIBRE):
    RA.tenir_reserve(engine.game_state, J, profil, engine.game_state["week"])


def _raconter(gs, *verbes):
    return [(e["geste"], e["cible"], e["nombre"]) for e in _gestes(gs) if e["geste"] in verbes]


# --- 1. Un an ------------------------------------------------------------------------
def _annee(profil, bac=True):
    """Fruits qui reviennent tous les deux mois, basilic ; et des noix, qui ne sèchent pas :
    celles qu'on ne mange pas finissent par se gâter."""
    engine = _monde(("tomate", "courgette", "basilic", "noyer"), bac=bac)
    auto, pic = JardinierAutomate(profil), 0
    for k in range(52):
        if k % 8 == 0:
            _regarnir(engine)
        auto.jouer_tick(engine)
        _semaine_passe(engine)
        pic = max(pic, len(reserve.lots(engine.game_state, J)))
    return engine.game_state, pic


def test_annee():
    print("\n[1] un an, avec bac")
    for nom, profil in (("LIBRE", LIBRE), ("BRIDE", BRIDE)):
        gs, pic = _annee(profil)
        n = Counter(e["geste"] for e in _gestes(gs))
        circuit = {"recolter", G.SECHER, G.GRAINES, G.COMPOST}
        if profil is BRIDE:
            circuit.add(G.MANGER)
        check(f"{nom} : tout le circuit au journal", circuit <= set(n), f"{dict(n)}, pic {pic}")
        check(f"{nom} : ne mange que s'il paie", (n[G.MANGER] > 0) == (profil is BRIDE))
        recoltes = _gestes(gs, "recolter")
        check(f"{nom} : aucune récolte vide",
              all(e["resultat"] == "ok" and e["nombre"] > 0 for e in recoltes))
        check(f"{nom} : la récolte a son point, la réserve n'en a pas",
              all(e["point"] for e in recoltes)
              and not any(e["point"] for e in _gestes(gs) if e["tile_id"] == "-"))
        check(f"{nom} : avec un bac, aucun gâté n'attend", not _impasses(gs))
        encore = _annee(profil)[0]
        check(f"{nom} : deux passes identiques",
              json.dumps(journal(gs)) == json.dumps(journal(encore))
              and repr(reserve.lots(gs, J)) == repr(reserve.lots(encore, J)))


# --- 2. Sans bac ---------------------------------------------------------------------
def test_sans_bac():
    print("\n[2] sans bac")
    gs, _ = _annee(LIBRE, bac=False)
    check("un an : une seule impasse, rien au compost",
          len(_impasses(gs)) == 1 and not _gestes(gs, G.COMPOST), f"{len(_impasses(gs))}")
    engine = _monde(bac=False)
    gs = engine.game_state
    _lot(gs, "tomate", 3, etat=reserve.GATE)
    _tenir(engine)
    _lot(gs, "basilic", 2, etat=reserve.GATE)
    _tenir(engine)
    check("un gâté de plus ne la redit pas", len(_impasses(gs)) == 1)
    _poser_bac(gs)
    _tenir(engine)
    check("un bac posé : tout y part, avec le nombre", not reserve.lots(gs, J)
          and _raconter(gs, G.COMPOST) == [("compost", "Tomate@réserve", 3),
                                           ("compost", "Basilic@réserve", 2)],
          str(_raconter(gs, G.COMPOST)))
    gs["eco"]["T0"].structures.clear()
    _lot(gs, "tomate", etat=reserve.GATE)
    _tenir(engine)
    check("le bac disparu : la situation est neuve, on la redit", len(_impasses(gs)) == 2)


# --- 3. Les règles -------------------------------------------------------------------
def test_regles():
    print("\n[3] règles")
    engine = _monde()
    gs = engine.game_state
    corps = gs["vigueur"][J]["corps"]
    _lot(gs, "pommier", 40, nourrit=3.0)
    _lot(gs, "tomate", 2, gout=-0.6)
    _lot(gs, "courgette", 1, gout=-0.1)
    _lot(gs, "fraisier", 2)
    corps["faim"] = RA.FAIM_NETTE - 0.01
    RA._manger(gs, J, gs["week"])
    check("sans faim nette, il ne mange pas", not _gestes(gs))
    corps["faim"] = 1.0
    RA._manger(gs, J, gs["week"])
    repas = _raconter(gs, G.MANGER)
    check("ce qui va se gâter d'abord, puis de quoi calmer la faim",
          repas[0] == ("manger", "Fraisier@réserve", 2) and repas[1][1] == "Pommier@réserve"
          and len(repas) == 2 and corps["faim"] < RA.FAIM_NETTE, f"{repas}")
    check("ni amer ni toxique", [l["nombre"] for l in reserve.lots(gs, J)][1:] == [2, 1])

    engine = _monde()
    gs = engine.game_state
    frais, brin, noix, tomate = (_lot(gs, "pommier"), _lot(gs, "basilic"), _lot(gs, "noyer"),
                                 _lot(gs, "tomate"))
    _tenir(engine)
    check("à la cueillette, seul le brin est mis à sécher",
          [l["etat"] for l in (frais, brin, tomate)] == ["frais", "qui_seche", "frais"])
    quand = {}
    for _ in range(25):
        for l in (frais, tomate, noix):
            if l["etat"] == reserve.QUI_SECHE:
                quand.setdefault(l["espece"], gs["week"] - l["semaine"])
        reserve.tick_reserve(gs)
        gs["week"] += 1
        _tenir(engine)
    check("tomate et pomme : à la moitié de leur garde ; la noix, jamais",
          quand == {"tomate": 2, "pommier": 10}, str(quand))

    engine = _monde()
    gs = engine.game_state
    graines = [Seed("tomate"), Seed("tomate")]
    _lot(gs, "tomate", 3, graines=graines)
    _lot(gs, "tomate", 1, graines=graines)
    _lot(gs, "pommier", 1, graines=[Seed("pommier")])
    _tenir(engine)
    check("banque vide : UNE tomate ouverte, le pommier refusé",
          _raconter(gs, G.GRAINES) == [("graines", "Tomate@réserve", 1)]
          and gs["player_seed_bank"].count() == 2, str(_raconter(gs, G.GRAINES)))
    _tenir(engine)
    check("banque garnie : on garde les fruits", len(_gestes(gs, G.GRAINES)) == 1)


# --- 4. Budget -----------------------------------------------------------------------
def _plan_recolte(engine, plant):
    plan = Plan("recolter", "vivant", plant, None, "organe_mur", 10)
    return (("T0", plant.y_cm, plant.x_cm), engine.tiles[0], engine._eco(None), plant, plan)


def test_budget():
    print("\n[4] budget")
    engine = _monde(("tomate", "courgette"))
    gs = engine.game_state
    tomate, courgette = engine.tiles[0].plants
    plans = [_plan_recolte(engine, p) for p in (tomate, courgette)]
    effort = FICHES["tomate"].effort
    st, auto = V.ensure_player(gs, J), JardinierAutomate(BRIDE)

    def retenus(courante):
        st["courante"] = courante
        return [p[3].name for p in auto._couper_au_budget(gs, J, plans)]
    check("assez pour 30 tomates : la suivante passe avec le reste",
          retenus(30 * effort + FICHES["courgette"].effort) == ["Tomate", "Courgette"])
    check("les tomates prennent tout : la courgette attend",
          retenus(30 * effort) == ["Tomate"])
    check("même pas une pièce : rien", retenus(min(effort, FICHES["courgette"].effort) / 2) == [])
    st["courante"] = 4 * effort
    res = executer(gs, J, engine._eco(None), tomate, plans[0][4])
    check("Vigueur courte : il cueille ce qu'il peut payer",
          res == ("ok", 4) and abs(st["courante"]) < 1e-9, f"{res}")


# --- 5. Comptes ----------------------------------------------------------------------
def test_comptes():
    print("\n[5] comptes")
    engine = _monde(("tomate",), palier=2)          # trois pièces par clic
    gs = engine.game_state
    ajouter_objectif(gs, Objectif("recolter", 5, "tomate", "o"))
    auto = JardinierAutomate(LIBRE)
    auto.jouer_tick(engine)
    un = progression(gs, "o")
    _semaine_passe(engine)
    auto.jouer_tick(engine)
    check("« récolter 5 tomates » compte les pièces", (un, est_accompli(gs, "o")) == (3, True))

    engine = _monde(("carotte", "ble"))
    gs, chronique = engine.game_state, Chronique()
    chronique.avant_tick(engine)
    auto.jouer_tick(engine)
    check("carotte et blé cueillis, le champ est vide", not engine.tiles[0].plants
          and [e["nombre"] for e in _gestes(gs, "recolter")] == [1, 1])
    check("journal : aucune mort", not [e for e in journal(gs) if e.get("type") == "mort"])
    chronique.apres_automate(engine, auto.cueillies)
    brut = chronique.brut()
    check("chronique : aucune mort, mais l'espèce a bien quitté le jardin",
          not brut["en_cours"]["morts"] and not brut["en_cours"]["morts_jeunes"]
          and {r["cause"] for r in brut["registre"]} == {"recolte"}, str(brut["registre"]))
    _semaine_passe(engine)
    auto.jouer_tick(engine)
    check("la liste des cueillies se vide au passage suivant", auto.cueillies == [])

    engine = _monde(("trefle",))
    trefle = engine.tiles[0].plants[0]
    # La rareté se lit sur la position et le seed du jardin : on cherche un seed qui la donne.
    engine.game_state["seed"] = next(s for s in range(100_000) if est_quatre_feuilles(trefle, s))
    JardinierAutomate(LIBRE).jouer_tick(engine)
    plans = [_plan_recolte(engine, trefle)]
    check("le trèfle à quatre feuilles reste au joueur",
          JardinierAutomate(LIBRE)._appliquer_part_recoltee(
              plans, engine.game_state["seed"]) == []
          and trefle in engine.tiles[0].plants and not _gestes(engine.game_state, "recolter"))

    engine = _monde()
    gs = engine.game_state
    _lot(gs, "tomate", 2, etat=reserve.GATE)
    _lot(gs, "basilic", 2)
    gs["vigueur"][J]["corps"]["effort"] = 7.0
    avant = V.ensure_player(gs, J)["courante"]
    gs["vigueur"][J]["corps"]["faim"] = 0.0
    JardinierAutomate(BRIDE).jouer_tick(engine)
    check("compost et séchage payés, l'effort du joueur intact",
          abs(V.ensure_player(gs, J)["courante"]
              - (avant - G.EFFORT[G.COMPOST] - G.EFFORT[G.SECHER])) < 1e-9
          and gs["vigueur"][J]["corps"]["effort"] == 7.0)
    V.ensure_player(gs, J)["courante"] = 0.0
    _lot(gs, "menthe", 2)
    n = len(_gestes(gs))
    JardinierAutomate(BRIDE).jouer_tick(engine)
    check("sans Vigueur : rien n'est joué ni noté", len(_gestes(gs)) == n)


# --- 6. Le vrai monde ----------------------------------------------------------------
def _pont(profil, bac):
    srv = SimServer()
    with contextlib.redirect_stdout(sys.stderr):
        srv.cmd_init({"config": "smoke", "seed": 42})
        gs = srv.engine.game_state
        if bac:
            premiere = gs["eco"][gs["tiles"][0].tile_id]
            premiere.structures.append(Structure(kind="bac", plot=(0, 0)))
        srv.cmd_automate({"op": "on", "profil": profil})
        for _ in range(52):
            srv.cmd_step_week({})
    return gs


def test_pont():
    print("\n[6] un an du vrai monde, par le pont")
    bride = {"paie_vigueur": True, "credite_maitrise": True, "ecrit_carnet": True}
    for nom, profil, bac in (("LIBRE, bac", {}, True), ("LIBRE, sans bac", {}, False),
                             ("BRIDE, bac", bride, True)):
        gs = _pont(profil, bac)
        n = Counter(e["geste"] for e in _gestes(gs) if e["resultat"] == "ok")
        gates = sum(l["etat"] == reserve.GATE for l in reserve.lots(gs, gs["current_player"]))
        check(f"{nom} : récoltes toutes pleines, impasse au plus une fois",
              n["recolter"] > 0 and all(e["nombre"] for e in _gestes(gs, "recolter"))
              and len(_impasses(gs)) == (0 if bac else min(1, gates)),
              f"{dict(n)}, {gates} gâtés")
        json.dumps(journal(gs))


def main() -> int:
    print("=== test_automate_reserve (récolte gardée ③) ===")
    for t in (test_annee, test_sans_bac, test_regles, test_budget, test_comptes, test_pont):
        t()
    ko = [n for n, ok in _results if not ok]
    print(f"\n{len(_results) - len(ko)}/{len(_results)} OK")
    return 1 if ko else 0


if __name__ == "__main__":
    sys.exit(main())
