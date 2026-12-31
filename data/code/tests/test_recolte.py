"""
SYMBIOSE — tests/test_recolte.py
RÉCOLTE GARDÉE ① (D137) : ce qu'on cueille quitte la plante et entre dans la réserve.

  1. Fiches : toute espèce du catalogue a une réponse, même « rien ».
  2. Fruits : retirés pour de vrai, mûrs seulement, le visé d'abord.
  3. Prix : effort × nombre, sans gain de Vigueur ni remise de maîtrise ; solde court.
  4. Paliers : pièces par clic.
  5. Brins : comptés, visés, ils repoussent ; hiver et fleurs.
  6. Pied et moisson : la plante part, sans laisser de mort.
  7. Réserve : lots, fusion, graines.
  8. Manger une feuille prend un brin.
  9. Pont : phrases, coût, quêtes (le trèfle à quatre feuilles a sa suite à lui).

Lancement (depuis data/code) :  python3 -m tests.test_recolte
"""
import contextlib
import re
import sys

from fields import init_eco
from plants import PLANT_CATALOGUE, PERENNIAL_CATALOGUE
from plants.base import Fruit
from sim import actions as A, nourriture, quetes as Q, reserve, vigueur as V
from sim.actions import recolte as R
from sim.maitrise import ensure_player_maitrise
from sim.recolte_fiches import BRIN, FICHES, FRUIT, MOISSON, PIED, RIEN
from tools.simserver.server import SimServer
from world import Tile

J = "joueur_1"
ETE = 20
CATALOGUE = {**PLANT_CATALOGUE, **PERENNIAL_CATALOGUE}
_results: list[tuple[str, bool]] = []


def check(nom, cond, detail=""):
    _results.append((nom, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {nom}" + (f" — {detail}" if detail else ""))


def proche(a, b):
    return abs(a - b) < 1e-9


def _monde(cle, fruits=(), semaine=ETE, vigueur=100.0):
    """Une plante mûre et saine, seule sur sa tuile. `fruits` = [(maturité, nombre)]."""
    tile = Tile(tile_id="T0", soil_type="terre")
    eco = init_eco("T0", 6, 8, fertilite=3.0, microbiome=3.0)
    gs = {"tiles": [tile], "eco": {"T0": eco}, "current_player": J, "week": semaine,
          "log": [], "seed": 42}
    V.ensure_player(gs, J)["courante"] = vigueur
    cls = CATALOGUE[cle]
    p = tile.add_plant(cls, 2, 3)
    p.current_stage = len(cls.growth_stages) - 1
    p.floraison = 1.0
    p.fruits = [Fruit(0, m, 0.05, n) for m, n in fruits]
    return gs, tile, eco, p


def _palier(gs, n):
    ensure_player_maitrise(gs, J)["objets"]["récolte"] = {"palier": n, "preuves": 0}


def _nombres(p):
    return [f.nombre for f in p.fruits]


def test_fiches():
    print("\n[1] fiches")
    check("toute espèce du catalogue a une ligne", set(FICHES) == set(CATALOGUE),
          f"{sorted(set(FICHES) ^ set(CATALOGUE))}")
    check("FRUIT = les espèces fruitières",
          {k for k, f in FICHES.items() if f.organe == FRUIT} == set(nourriture.FICHES))
    pleines = {k: f for k, f in FICHES.items() if f.organe != RIEN}
    check("un nom, un effort, une valeur, une garde partout",
          all(f.un and f.plusieurs and f.effort > 0 and f.nourrit > 0 and f.garde > 0
              for f in pleines.values()))
    check("les stades nommés existent",
          all(f.stade in [s.name for s in CATALOGUE[k].growth_stages]
              for k, f in pleines.items() if f.organe != FRUIT))
    check("des places pour les brins, et pour eux seuls",
          all((f.brins > 0) == (f.organe == BRIN) for f in FICHES.values()))
    check("la moisson donne de la paille", all(
        CATALOGUE[k].mulch_source == "paille" for k, f in FICHES.items() if f.organe == MOISSON))


def test_fruits():
    print("\n[2] fruits")
    gs, tile, eco, p = _monde("tomate", [(1.0, 1), (1.1, 1), (0.5, 1)])
    a = A.recolter(gs, J, p, eco)
    b = A.recolter(gs, J, p, eco)
    c = A.recolter(gs, J, p, eco)
    check("deux récoltes prennent deux fruits différents",
          (a.nombre, b.nombre) == (1, 1) and [f.maturite for f in p.fruits] == [0.5])
    check("le vert reste : refus « vert », sans dépense", c.nombre == 0 and c.refus == R.R_VERT
          and proche(V.ensure_player(gs, J)["courante"], 100.0 - 2 * 0.15))
    check("la plante est vivante, le sol n'a rien reçu", p.is_alive
          and not any(x.masse for ligne in eco.litiere for cell in ligne for x in cell))
    gs, tile, eco, p = _monde("pommier", [(1.0, 5), (0.5, 5), (1.0, 5)])
    check("fruit visé vert : refus, même s'il y en a de mûrs à côté",
          A.recolter(gs, J, p, eco, fruit_index=1).refus == R.R_VERT and _nombres(p) == [5, 5, 5])
    A.recolter(gs, J, p, eco, fruit_index=2)
    check("la cohorte visée d'abord", _nombres(p) == [5, 5, 4])
    gs, tile, eco, p = _monde("pommier")
    check("arbre sans fruit : refus", A.recolter(gs, J, p, eco).refus == R.R_SANS_FRUIT)


def test_prix():
    print("\n[3] prix")
    gs, tile, eco, p = _monde("tomate", [(1.0, 30)])
    st, vues = V.ensure_player(gs, J), []
    for _ in range(8):
        vues.append(st["courante"])
        A.recolter(gs, J, p, eco)
    check("plus de source de Vigueur : chaque récolte coûte",
          all(a > b for a, b in zip(vues, vues[1:])) and proche(st["courante"], 100 - 8 * 0.15))
    effort = FICHES["pommier"].effort
    couts = []
    for palier in (0, 3):
        gs, tile, eco, p = _monde("pommier", [(1.0, 100)])
        _palier(gs, palier)
        prise = A.recolter(gs, J, p, eco)
        couts.append(prise.effort / prise.nombre)
        check(f"palier {palier} : débité = effort annoncé",
              proche(100.0 - V.ensure_player(gs, J)["courante"], prise.effort))
    check("la maîtrise ne baisse pas le prix d'une pièce",
          all(proche(c, effort) for c in couts), f"{couts}")
    gs, tile, eco, p = _monde("pommier", [(1.0, 100)], vigueur=3.2 * effort)
    _palier(gs, 3)
    check("solde court : on prend ce qu'on peut payer", A.recolter(gs, J, p, eco).nombre == 3
          and _nombres(p) == [97])
    reste = V.ensure_player(gs, J)["courante"]
    check("même pas un : refus sans dépense", A.recolter(gs, J, p, eco).refus == R.R_FATIGUE
          and V.ensure_player(gs, J)["courante"] == reste and _nombres(p) == [97])
    gs["options"] = {J: {"vigueur_infinie": True}}
    check("Vigueur infinie : dix pommes, rien de débité", A.recolter(gs, J, p, eco).nombre == 10
          and V.ensure_player(gs, J)["courante"] == reste)


def test_paliers():
    print("\n[4] paliers")
    for palier, attendu in ((0, 1), (1, 1), (2, 3), (3, 10), (4, 30), (5, 200)):
        gs, tile, eco, p = _monde("cerisier", [(1.0, 50)] * 4)
        _palier(gs, palier)
        n = A.recolter(gs, J, p, eco).nombre
        check(f"palier {palier} → {attendu}", n == attendu and sum(_nombres(p)) == 200 - n, n)


def test_brins():
    print("\n[5] brins")
    gs, tile, eco, p = _monde("basilic")
    total = FICHES["basilic"].brins

    def litiere():
        return sum(x.masse for ligne in eco.litiere for cell in ligne for x in cell)
    A.recolter(gs, J, p, eco, brin=3)
    un = litiere()
    check("le brin visé est pris", p.brins_pris == {3: ETE})
    check("le même brin ne se prend pas deux fois",
          A.recolter(gs, J, p, eco, brin=3).refus == R.R_REPOUSSE)
    while A.recolter(gs, J, p, eco).nombre:
        pass
    check("tous pris, un par un", len(p.brins_pris) == total and p.is_alive)
    check("résidu au sol proportionnel aux brins pris",
          un > 0 and proche(litiere(), total * un), f"{un} puis {litiere()}")
    p.genes["repousse"] = 2.0
    gs["week"] = ETE + 3
    encore = A.disponible(p, gs["week"])
    gs["week"] = ETE + 4
    check("il repousse en 8 semaines ÷ gène `repousse`",
          encore == (0, R.R_REPOUSSE) and A.disponible(p, gs["week"]) == (total, None))
    gs, tile, eco, p = _monde("menthe", semaine=45)
    check("une vivace qui dort l'hiver ne donne rien",
          A.recolter(gs, J, p, eco).refus == R.R_HIVER)
    gs["week"] = 52 + ETE
    check("mais l'été de l'an 2, oui", A.recolter(gs, J, p, eco).nombre == 1)
    gs, tile, eco, p = _monde("lavande")
    p.floraison = 0.1
    check("pas de fleur, pas de brin de lavande",
          A.recolter(gs, J, p, eco).refus == R.R_PAS_EN_FLEUR)
    gs, tile, eco, p = _monde("poivron")
    p.current_stage = 1
    check("poivron trop jeune", A.recolter(gs, J, p, eco).refus == R.R_JEUNE)
    gs, tile, eco, p = _monde("tournesol")
    check("rien à prendre : refus sans dépense", A.recolter(gs, J, p, eco).refus == R.R_RIEN
          and V.ensure_player(gs, J)["courante"] == 100.0 and reserve.CLE not in gs)


def test_plante_entiere():
    print("\n[6] pied entier et moisson")
    gs, tile, eco, p = _monde("carotte")
    p.current_stage, p.age_weeks = 1, 5
    check("carotte en rosette depuis cinq semaines : trop jeune",
          A.recolter(gs, J, p, eco).refus == R.R_JEUNE)
    p.age_weeks = 6
    sol = eco.summary()["om_fresh"]
    prise = A.recolter(gs, J, p, eco)
    check("carotte prise : la plante est partie, ses fanes restent",
          prise.organe == PIED and tile.plants == [] and not p.morte
          and eco.summary()["om_fresh"] > sol)
    for cle in ("ble", "seigle"):
        gs, tile, eco, p = _monde(cle)
        temoin = _monde(cle)
        A.recolter_paille(temoin[0], J, temoin[3], temoin[2])
        prise = A.recolter(gs, J, p, eco)
        check(f"{cle} moissonné : parti, sans mort ni bois au sol",
              prise.organe == MOISSON and tile.plants == [] and p.bois_restant == 0.0)
        check(f"{cle} : paille au barème de `recolter_paille`",
              gs["mulch_stock"] == temoin[0]["mulch_stock"] and gs["mulch_stock"]["paille"] > 0)


def test_reserve():
    print("\n[7] réserve")
    gs, tile, eco, p = _monde("tomate", [(1.0, 2), (1.2, 2)])
    check("lire n'écrit rien", reserve.lots(gs, J) == [] and reserve.CLE not in gs)
    _palier(gs, 3)
    attendu = sum(R.nourrit_fruit(p, eco, f) * f.nombre for f in p.fruits)
    A.recolter(gs, J, p, eco)
    lot, = reserve.lots(gs, J)
    check("même pied, même semaine : un seul lot", lot["nombre"] == 4 and p.fruits == [])
    check("la valeur totale est conservée par la moyenne",
          attendu > 0 and proche(lot["nourrit"] * 4, attendu))
    check("goût et matière du fruit", lot["gout"] == p.gene("appetence_fruit")
          and proche(lot["masse"], 0.05))
    a, b = lot["graines"]
    check("deux graines de tomate, différentes", a.species == b.species == "tomate"
          and a.genes != b.genes)
    gs2, _, eco2, p2 = _monde("tomate", [(1.0, 2), (1.2, 2)])
    _palier(gs2, 3)
    A.recolter(gs2, J, p2, eco2)
    check("deux passes identiques", reserve.lots(gs2, J) == [lot])
    p.fruits = [Fruit(0, 1.0, 0.05, 1)]
    gs["week"] += 1
    A.recolter(gs, J, p, eco)
    check("semaine suivante : un autre lot, un autre id",
          [x["id"] for x in reserve.lots(gs, J)] == [1, 2])
    reserve.retirer(gs, J, lot, 3)
    reste = lot["nombre"]
    reserve.retirer(gs, J, lot, 1)
    check("retirer, puis le lot vidé disparaît",
          reste == 1 and [x["id"] for x in reserve.lots(gs, J)] == [2])
    gs, tile, eco, p = _monde("figuier", [(1.0, 1)])
    A.recolter(gs, J, p, eco)
    check("figue stérile sous ce climat : pas de graine",
          reserve.lots(gs, J)[0]["graines"] == [])


def test_manger():
    print("\n[8] manger une feuille prend un brin")
    gs, tile, eco, p = _monde("basilic", vigueur=10.0)
    A.recolter(gs, J, p, eco)
    lot, = reserve.lots(gs, J)
    g = A.manger(gs, J, p, eco, brin=5)
    check("le brin visé est mangé", set(p.brins_pris) == {0, 5})
    check("il vaut ce que vaut le brin gardé, goût compris",
          g > 0 and proche(g, lot["nourrit"] * (1 + lot["gout"])))
    while A.manger(gs, J, p, eco) is not None:
        pass
    check("plus de brin : rien n'est mangé", len(p.brins_pris) == FICHES["basilic"].brins)
    gs, tile, eco, p = _monde("tomate")
    check("feuille de tomate : comme avant, elle empoisonne",
          A.manger(gs, J, p, eco) < 0 and p.brins_pris == {})


def _cibler(tile, p, **plus):
    return {"tile": tile.tile_id, "x_cm": p.x_cm, "y_cm": p.y_cm, **plus}


def test_pont():
    print("\n[9] pont")
    srv = SimServer()
    with contextlib.redirect_stdout(sys.stderr):
        srv.cmd_init({"config": "smoke", "seed": 42})
    gs = srv.engine.game_state
    tile = gs["tiles"][0]
    tile.plants.clear()
    p = tile.add_plant(CATALOGUE["tomate"], 2, 2)
    p.current_stage, p.fruits = 3, [Fruit(0, 0.4, 0.05), Fruit(0, 1.0, 0.05, 20)]
    Q.ajouter_quete(gs, Q.Quete(id="q", donneur="Marcel",
                                condition=("recolte_cumulee", "recolter", 12, "tomate")))

    def agir(verbe="recolter", **plus):
        return srv.cmd_action({"verb": verbe, "target": _cibler(tile, p, **plus)})["result"]

    r = agir(fruit=1)
    check("une tomate : coût réel, phrase", r["applied"] and proche(r["cost"], 0.15)
          and r["message"] == "cueilli : une tomate, à la réserve", r["message"])
    check("la quête avance d'un", Q.progression(gs, "q") == 1)
    _palier(gs, 3)
    r = agir()
    check("dix d'un clic : la quête avance de dix, aucun chiffre dans la phrase",
          r["applied"] and Q.progression(gs, "q") == 11 and not re.search(r"\d", r["message"]),
          r["message"])
    agir()
    check("la quête s'accomplit sans déborder", Q.progression(gs, "q") == 12
          and Q.est_accomplie(gs, "q"))
    for quoi, plus in (("fruit vert", {"fruit": 0}), ("fruit absent", {"fruit": 7}),
                       ("fruit non entier", {"fruit": True}), ("brin sur une tomate", {"brin": 0})):
        r = agir(**plus)
        check(f"{quoi} : refus sans coût", not r["applied"] and r["cost"] == 0.0, r["message"])
    p = tile.add_plant(CATALOGUE["basilic"], 4, 4)
    p.current_stage = 1
    p.brins_pris = {k: gs["week"] for k in range(FICHES["basilic"].brins)}
    r = agir("manger")
    check("manger un basilic dégarni : refus en mots", not r["applied"]
          and "repousser" in r["message"], r["message"])


def main() -> int:
    print("=== test_recolte ===")
    for t in (test_fiches, test_fruits, test_prix, test_paliers, test_brins,
              test_plante_entiere, test_reserve, test_manger, test_pont):
        t()
    rates = [n for n, ok in _results if not ok]
    print(f"\n{len(_results) - len(rates)}/{len(_results)} ok" + (f" — KO : {rates}" if rates else ""))
    return 1 if rates else 0


if __name__ == "__main__":
    sys.exit(main())
