"""
SYMBIOSE — tests/test_gel_et_menu.py
Le gel de printemps et le menu des ravageurs (relève des vivaces ③, EX-37 à EX-39).

  A. la souche : une vivace basse perd toutes ses feuilles au gel et repart ; seul un froid
     extrême la tue ; une annuelle et un arbre meurent au même froid qu'avant ;
  B. la paille : la nuit la compte, le pied paillé garde ses feuilles là où le pied nu les perd ;
  C. le menu : chaque ravageur mord d'abord ses plantes, et ne vit que d'elles ;
  D. le goût : celui de l'espèce ne compte plus pour les ravageurs, celui de la lignée si.

Exécutable : python3 -m tests.test_gel_et_menu
"""
import sys

from fields import init_eco
from fields.ecofields import PAILLAGE_DOSE
from fields.ecofields.thermique import t_min_nuit_at, t_min_nuit_type_at
from fields.population.menu import MENU, part
from fields.population.resources import _feuillage_pour, _limace_food_grid
from plants.catalogue import PERENNIAL_CATALOGUE, PLANT_CATALOGUE
from plants.caracteres import neutre
from sim.effects.herbivorie import RAVAGEURS, facteur_gout, herbivorie_atteinte, sommes_feuillage
from sim.engine import Engine
import sim.engine.reponse_thermique as RT
from tests.test_herbivorie_atteinte import _Eco, _Tuile, _herbacee
from world import Tile

CATALOGUE = {**PLANT_CATALOGUE, **PERENNIAL_CATALOGUE}
_results: list[bool] = []


def check(nom: str, ok: bool, detail="") -> None:
    _results.append(bool(ok))
    print(f"  {'✅' if ok else '❌'} {nom}" + (f"  [{detail}]" if detail != "" else ""))


def _lab(*cles):
    tile = Tile(tile_id="T0", soil_type="terre", grid_rows=8, grid_cols=8)
    eco = init_eco("T0", 8, 8, humidite=1.2, fertilite=1.2, microbiome=0.3)
    plantes = [tile.add_plant(CATALOGUE[cle], 1 + 2 * i, 3) for i, cle in enumerate(cles)]
    for p in plantes:
        p.current_stage = len(p.plant_class.growth_stages) - 1
    gs = {"tiles": [tile], "eco": {"T0": eco}, "scores": {}, "seed": 42,
          "current_player": "j1", "week": 2, "log": []}
    return Engine(gs), tile, eco, plantes


def _nuit(moteur, tile, eco, degres_sous_limite, p):
    """Une nuit forcée, tant de degrés sous la limite de gel de `p`."""
    garde, froid = RT.t_min_nuit_at, p.lim_gel() - degres_sous_limite
    RT.t_min_nuit_at = lambda *a: froid
    try:
        moteur._tick_nuit_froide(tile, eco, 2.0, 0.0)
    finally:
        RT.t_min_nuit_at = garde


# --- A. la souche -------------------------------------------------------------
def test_souche():
    print("\n[A] la souche")
    basses = ("fraisier", "menthe", "bambou", "consoude", "ortie", "violette")
    for cle in basses:
        moteur, tile, eco, (p,) = _lab(cle)
        reserves = p.reserves
        _nuit(moteur, tile, eco, 6.0, p)
        check(f"{cle}, 6 °C sous sa limite : plus une feuille, vivante, réserves intactes",
              p.is_alive and p.feuillage == 0.0 and p.reserves == reserves,
              f"feuillage {p.feuillage:.2f}")
    moteur, tile, eco, (p,) = _lab("fraisier")
    _nuit(moteur, tile, eco, 2.0, p)
    check("fraisier, 2 °C sous sa limite : la moitié des feuilles, comme avant",
          abs(p.feuillage - 0.5) < 1e-9, f"{p.feuillage:.2f}")
    _nuit(moteur, tile, eco, 12.5, p)
    check("fraisier, 12,5 °C sous sa limite : la souche gèle, il meurt", not p.is_alive)
    for cle, tient, meurt in (("carotte", 3.5, 4.5), ("basilic", 3.5, 4.5), ("pommier", 7.5, 8.5)):
        for ecart, vivant in ((tient, True), (meurt, False)):
            moteur, tile, eco, (p,) = _lab(cle)
            _nuit(moteur, tile, eco, ecart, p)
            check(f"{cle}, {ecart} °C sous sa limite : {'vit' if vivant else 'meurt'}, comme avant",
                  p.is_alive is vivant)
    sans = [cle for cle, c in CATALOGUE.items()
            if (c.life_cycle != "perennial" or c.ligneux and c.procedural_growth) and c.marge_souche()]
    check("ni annuelle ni arbre n'a de souche qui repart", not sans, sans)


# --- B. la paille -------------------------------------------------------------
def test_paille():
    print("\n[B] la paille")
    _, _, eco, _ = _lab()
    eco.poser_mulch(4, 4, "paille", PAILLAGE_DOSE)
    nu, paille = (t_min_nuit_at(eco, 4, c, 0.0, 0.0) for c in (3, 4))
    type_nu, type_paille = (t_min_nuit_type_at(eco, 4, c, 0.0, 0.0) for c in (3, 4))
    check("nuit claire : la terre paillée reste moins froide", paille > nu + 1.0,
          f"{nu:.1f} → {paille:.1f} °C")
    check("la nuit ordinaire aussi (rosée, givre)", type_paille > type_nu)
    eco.poser_mulch(4, 4, "paille", 1.0)
    eco.snow = 1.0
    check("paille et neige ensemble : jamais plus chaud que l'air",
          t_min_nuit_at(eco, 4, 4, -5.0, 0.0) <= -5.0)
    moteur, tile, eco, (a, b) = _lab("fraisier", "fraisier")
    eco.poser_mulch(*b.position, "paille", PAILLAGE_DOSE)
    # Un air qui met le pied nu 3 °C sous sa limite, le pied paillé au-dessus de la sienne.
    air = a.lim_gel() - 3.0 - t_min_nuit_at(eco, *a.position, 0.0, 0.0)
    moteur._tick_nuit_froide(tile, eco, air, 0.0)
    check("même gel : le fraisier paillé garde au moins 10 points de feuillage de plus",
          b.feuillage >= a.feuillage + 0.10, f"nu {a.feuillage:.2f}, paillé {b.feuillage:.2f}")


# --- C. le menu ---------------------------------------------------------------
def _perte(cle, **densites) -> float:
    p = _herbacee(cle)
    eco = _Eco(**densites)
    muts = herbivorie_atteinte(p, eco, sommes_feuillage(_Tuile(p), eco, "ete"), "ete")
    return sum(m.feuillage for m in muts)


def test_menu():
    print("\n[C] le menu")
    inconnues = [k for m in MENU.values() for k in m.especes if k not in CATALOGUE]
    familles = {c.family for c in CATALOGUE.values()}
    check("chaque espèce et chaque famille du menu existe au catalogue", not inconnues
          and all(f in familles for m in MENU.values() for f in m.familles), inconnues or "")
    check("chaque ravageur qui mord a son menu", {r.nom for r in RAVAGEURS} == set(MENU))
    check("l'espèce passe avant la famille, la famille avant le reste",
          part("chenille", CATALOGUE["fraisier"]) == 0.3
          and part("chenille", CATALOGUE["pommier"]) == 1.0
          and part("chenille", CATALOGUE["basilic"]) == MENU["chenille"].defaut)
    ortie, thym = _perte("ortie", chenille=0.15), _perte("thym", chenille=0.15)
    check("la chenille prend plus à l'ortie qu'au thym", ortie > 4 * thym, f"{ortie:.4f} / {thym:.4f}")
    basilic, thym = _perte("basilic", limace=0.15), _perte("thym", limace=0.15)
    check("la limace prend plus au basilic qu'au thym", basilic > 3 * thym, f"{basilic:.4f} / {thym:.4f}")
    basilic, thym = _perte("basilic", puceron=0.3), _perte("thym", puceron=0.3)
    check("le puceron préfère le basilic au thym", basilic > thym, f"{basilic:.4f} / {thym:.4f}")
    check("le doryphore ne mord que les Solanacées",
          _perte("tomate", doryphore=0.3) > 0.0 == _perte("ortie", doryphore=0.3))
    print("     … et chacun ne vit que de son menu")
    for ravageur, aimee, delaissee in (("chenille", "ortie", "thym"), ("limace", "basilic", "thym"),
                                       ("puceron", "basilic", "lavande"), ("doryphore", "tomate", "ortie")):
        grille = _feuillage_pour(ravageur)
        nourri = {}
        for cle in (aimee, delaissee):
            _, tile, eco, (p,) = _lab(cle)
            g = grille(eco, tile, tile.plants)
            nourri[cle] = g[p.position[0]][p.position[1]]
        check(f"{ravageur} : mieux nourri par {aimee} que par {delaissee}",
              nourri[aimee] > nourri[delaissee], nourri)
    _, tile, eco, (b, t) = _lab("basilic", "thym")
    g = _limace_food_grid(eco, tile, tile.plants)
    (r1, c1), (r2, c2) = b.position, t.position
    check("la limace entière (litière comprise) suit aussi", g[r1][c1] > g[r2][c2])


# --- D. le goût ---------------------------------------------------------------
def test_gout():
    print("\n[D] le goût")
    for cle in ("basilic", "tomate", "ortie"):
        p = _herbacee(cle)
        n = neutre("appetence_feuille", p.plant_class)
        facteurs = []
        for ecart in (-0.2, 0.0, 0.2):
            p.genes = {"appetence_feuille": n + ecart}
            facteurs.append(facteur_gout(p))
        check(f"{cle} : la lignée la plus douce est la plus broutée",
              facteurs[0] < facteurs[1] < facteurs[2])
        p.genes = {"appetence_feuille": n, "parfum": 1.0, "coriacite_feuille": 1.0}
        check(f"{cle} : au goût moyen de son espèce, ni plus ni moins",
              abs(facteur_gout(p) - 1.0) < 1e-9, f"goût {n:+.1f}")


if __name__ == "__main__":
    for t in (test_souche, test_paille, test_menu, test_gout):
        t()
    print(f"\n[gel et menu] {sum(_results)}/{len(_results)} OK")
    sys.exit(0 if all(_results) else 1)
