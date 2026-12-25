"""
SYMBIOSE — tests/test_place_en_surface.py
LA PLACE SE COMPTE EN SURFACE (sprint sous-sol commun ④) : une graine lève si elle a de la
lumière et de la place au-dessus de la terre. Ni les racines des voisines, ni la couronne
d'un arbre ne prennent la place. Exigence EX-7.
Conception : `docs/champs/sol/conception_sous_sol_commun.md`, point 6.

  A. Pied d'arbre : 60 graines de plantain sous un pommier adulte contre 60 en terre libre,
                    30 semaines, trois graines de monde : au moins 60 % des levées.
  B. Tapis        : sous un vrai tapis de trèfle, presque rien ne lève, ni semé ni sauvage.
  C. Racines      : à lumière égale, un sol plein de racines lève autant qu'un sol vide.
  D. Recrues      : une tige ou un tapis fermé refuse la parcelle, une racine non.

Lancement (depuis data/code/) :  python3 -m tests.test_place_en_surface
"""
import sys

import sim.monde_complet as monde_complet
from bancs.base import build_banc_tile
from fields.seedbank import SEED_ARCHETYPES, deposer_grain_sauvage, grain_sauvage
from plants import AppleTree, Clover
from plants.perennials.forestiers import HornbeamTree
from plants.species import PlantainLanceole
from sim.clonal import COUVERTURE_SATURATION
from sim.engine import Engine
from sim.succession import succession

SEUIL_EX7 = 0.60
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail else ""))


def _moteur(cote=8, graine=42):
    """Une tuile de bonne terre dans son moteur, sans herbes sauvages."""
    tile, eco = build_banc_tile("T0", "terre", cote, cote,
                                humidite=1.2, fertilite=1.0, microbiome=0.3)
    return tile, eco, Engine({"tiles": [tile], "eco": {"T0": eco}, "seed": graine,
                              "feral_off": True, "log": [], "week": 1})


def _pommier(tile, r, c, graine=42):
    """Pommier adulte, branches et racines déployées."""
    arbre = tile.add_plant(AppleTree, r, c)
    monde_complet._mettre_adulte(arbre, graine, 1)
    monde_complet._pre_vieillir_arbre(arbre, graine, 1)
    return arbre


# Vingt parcelles à moins de 1,5 m du pied (4, 4) ; trois graines chacune, les 60 d'EX-7.
PARCELLES = [(r, c) for r in range(2, 7) for c in range(2, 7) if (r, c) != (4, 4)][:20]


def _semer(tile, parcelles, par_parcelle=3):
    """Graines de plantain prêtes à lever, périmées au bout d'un an."""
    for r, c in parcelles:
        for _ in range(par_parcelle):
            grain = grain_sauvage(PlantainLanceole, {}, {}, "chute", 0, None, None)
            grain.levee_des = 0
            assert deposer_grain_sauvage(tile, r, c, grain)


def _semees(journal):
    """Levées de graines semées, lues au journal : compter les graines qui manquent en
    terre compterait aussi celles que le mulot a mangées."""
    return sum("Levée (semé par chute)" in ligne for ligne in journal)


def test_pied_arbre():
    print("\n[A] au pied d'un pommier adulte (EX-7)")
    for graine in (42, 7, 2026):
        n = {}
        for lieu in ("arbre", "libre"):
            tile, _, eng = _moteur(graine=graine)
            if lieu == "arbre":
                arbre = _pommier(tile, 4, 4, graine)
            _semer(tile, PARCELLES)
            for _ in range(30):
                eng.tick_semaine()
            n[lieu] = _semees(eng.game_state["log"])
        check(f"graine {graine} : sous l'arbre, au moins 60 % de la terre libre",
              arbre.is_alive and n["libre"] >= 20 and n["arbre"] >= SEUIL_EX7 * n["libre"],
              f"{n['arbre']} levées contre {n['libre']}, sur 60 graines")


def test_tapis():
    print("\n[B] sous un vrai tapis de trèfle")
    for graine in (42, 7, 2026):
        n = {}
        # Trèfles adultes par parcelle. Pour mémoire, deux : ils finissaient de fermer le tapis
        # tout seuls en cinq semaines. Une touffe n'avance plus qu'une fois l'an.
        for pieds in (0, 3):
            tile, eco, eng = _moteur(graine=graine)
            for r in range(8):
                for c in range(8):
                    for _ in range(pieds):
                        tile.add_plant(Clover, r, c).current_stage = len(Clover.growth_stages) - 1
            for _ in range(5):                  # le tapis se ferme, puis on sème
                eng.tick_semaine()
            _semer(tile, PARCELLES)
            for _ in range(12):
                eng.tick_semaine()
            n[pieds] = _semees(eng.game_state["log"])
        check(f"graine {graine} : presque aucune graine ne lève", n[0] >= 20
              and n[3] <= 0.10 * n[0], f"{n[3]} levées contre {n[0]} en terre nue")

    nu, dense = _levees(0.0, sauvages=True), _levees(0.95, sauvages=True)
    check("aucune herbe sauvage n'y lève", nu > 0 and dense == 0, f"{dense} contre {nu}")

    tile, eco, _ = _moteur()
    arbre = _pommier(tile, 4, 4)
    eco.tick_couverture(tile.plants, "ete")
    check("la couronne d'un arbre ne compte pas comme un tapis",
          len(arbre.foliar_plots) > 9 and eco.couverture_sol.total() == 0.0)


def _niche_ouverte(eco):
    """Niche favorable partout, banque d'archétypes pleine."""
    eco.lumiere.fill(1.0)
    eco.disturbance.fill(1.0)
    eco.soil_memory_deep.fill(0.0)
    eco.temperature_sol.fill(16.0)
    for r in range(eco.rows):
        for c in range(eco.cols):
            for a in SEED_ARCHETYPES:
                eco.seed_bank.data[r][c][a] = 1.0


def _levees(couvert=0.0, *, sauvages=False, arbre=False):
    """Levées d'une semaine sur 36 parcelles à la niche ouverte, `succession` seule."""
    tile, eco, eng = _moteur(cote=6)
    _niche_ouverte(eco)
    eco.couverture_sol.fill(couvert)
    eng.game_state["feral_off"] = not sauvages
    if arbre:
        racines = _pommier(tile, 3, 3).root_plots
        assert sum(tile.is_valid_plot(*rc) for rc in racines) >= 34, "racines partout"
    if not sauvages:
        _semer(tile, [(r, c) for r in range(6) for c in range(6)], 1)
    mot = "Germination : " if sauvages else "Levée (semé"
    return sum(mot in ligne for ligne in succession(eng.game_state, tile, eco, 1))


def test_racines():
    print("\n[C] une tuile pleine de racines, à lumière égale")
    for nom, sauvages in (("graines semées", False), ("herbes sauvages", True)):
        sans, avec = _levees(sauvages=sauvages), _levees(sauvages=sauvages, arbre=True)
        check(f"{nom} : autant de levées", sans == avec > 0, f"{avec} contre {sans}")


def _recrue(couvert=0.0, tige=False):
    """Parcelle de la recrue directe d'un charme mûr. La plus claire est (4, 5), en
    plein dans les racines de la mère : c'est là qu'elle va, sauf si la place est prise.
    La mère était une consoude : depuis la relève des vivaces, seuls les arbres ont encore
    une recrue directe, les vivaces sèment de vraies graines (`tests/test_graines_vivaces.py`)."""
    tile, eco, eng = _moteur()
    mere = tile.add_plant(HornbeamTree, 4, 4)
    mere.age_years = float(HornbeamTree.maturity_years)
    mere.fecondation = 1.0
    assert (4, 5) in mere.root_plots
    eco.lumiere.fill(0.5)
    eco.lumiere.set(4, 5, 1.0)
    eco.couverture_sol.set(4, 5, couvert)
    if tige:
        tile.add_plant(PlantainLanceole, 4, 5)
    avant = len(tile.plants)
    taux, HornbeamTree.reproduction_rate = HornbeamTree.reproduction_rate, 1.0
    try:
        eng._reproduction(tile, eco, 40)
    finally:
        HornbeamTree.reproduction_rate = taux
    neuves = [p.position for p in tile.plants[avant:]]
    assert len(neuves) == 1, neuves
    return neuves[0]


def test_recrues():
    print("\n[D] recrues directes")
    for nom, options, prise in (
            ("une racine ne refuse pas la parcelle", {}, False),
            ("une tige la refuse", {"tige": True}, True),
            ("un tapis fermé la refuse", {"couvert": COUVERTURE_SATURATION}, True),
            ("un tapis encore ouvert, non", {"couvert": COUVERTURE_SATURATION - 0.01}, False)):
        ou = _recrue(**options)
        check(nom, (ou != (4, 5)) == prise, f"recrue en {ou}")


def main():
    test_pied_arbre()
    test_tapis()
    test_racines()
    test_recrues()
    n_ok = sum(ok for _, ok in _results)
    print(f"\n[test_place_en_surface] {n_ok}/{len(_results)} OK")
    sys.exit(0 if n_ok == len(_results) else 1)


if __name__ == "__main__":
    main()
