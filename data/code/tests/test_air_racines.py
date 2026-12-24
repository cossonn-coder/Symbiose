"""
SYMBIOSE — tests/test_air_racines.py
L'AIR DES RACINES (sprint « l'air qui sèche » ②). Conception :
`docs/champs/sol/conception_air_qui_seche.md`, §2 point 4.

  1. ÉCHELLE  — 2,0 = gros trous vides, 3,0 = pleins, la même lecture dans toutes les terres ;
  2. ARGILE   — simplement pleine, elle n'étouffe pas ; gorgée à 20 °C, si ; à 4 °C, bien moins ;
  3. LECTEURS — prélèvement et bilan lisent cette échelle, une seule fois ; terre hors tuile aussi ;
  4. POTS     — un pot lit son humidité brute ; la tuile sous un bac, l'échelle commune.

Lancement (depuis data/code/) :  python3 -m tests.test_air_racines
"""
import sys

from fields import HUM_EXCES, init_eco
from fields.ecofields.constants import STRUCTURE_INIT_PAR_SOL
from fields.ecofields.uptake import facteur_asphyxie
from fields.sous_sol import sous_sol_du_monde
from fields.sous_sol.eau import (CAPACITE_CHAMP, TROUS, bornes_haut, capacite_champ, en_h,
                                 eau_et_air)
from plants import PERENNIAL_CATALOGUE
from sim.engine import Engine
from sim.engine.racines import manque_air
from tests.test_maladies_racines import _adulte
from tests.test_sous_sol import _monde
from world import Tile, make_container

_results = []


def check(nom, vrai, detail=""):
    _results.append(bool(vrai))
    print(f"  {'✅' if vrai else '❌'} {nom}" + (f" — {detail}" if detail else ""))


def _terre(sol: str, gros_trous: float):
    """Une tuile dont le haut a sa réserve pleine et cette part de ses gros trous dans l'eau."""
    eco = init_eco("A", 4, 4, soil_type=sol)
    for r in range(4):
        for c in range(4):
            cc, reserve, trous = bornes_haut(eco, r, c)
            eco.humidite.set(r, c, en_h(reserve + gros_trous * trous, cc, reserve, trous))
    eco.lumiere.fill(1.0)
    return eco


def _vivre(sol: str, gros_trous: float, t_air: float, semaines: int = 16):
    """Un pommier adulte, `semaines` dans une terre tenue à ce point : (mémoire d'asphyxie,
    racines perdues, facteur qui le limite)."""
    eco = _terre(sol, gros_trous)
    eco.temperature.fill(t_air)
    eco.temperature_sol.fill(t_air)
    tuile = Tile(tile_id="A", soil_type=sol, grid_rows=4, grid_cols=4)
    arbre = _adulte(tuile, "pommier", 1, 1, PERENNIAL_CATALOGUE)
    moteur = Engine({"tiles": [tuile], "eco": {"A": eco}, "week": 14, "log": []})
    for _ in range(semaines):
        moteur._update_physiology(tuile, eco)
    return arbre.asphyxie_memory, arbre.pourriture_memory, arbre.limitant


def test_echelle():
    print("\n[1] une échelle commune à toutes les terres")
    for sol, cc in CAPACITE_CHAMP.items():
        check(f"{sol} : réserve pleine = gros trous vides, à ras bord = 3",
              eau_et_air(cc, cc) <= 2.0 and eau_et_air(3.0, cc) == 3.0
              and abs(eau_et_air(cc + 1e-9, cc) - 2.0) < 1e-6)
    lues = {sol: _terre(sol, 0.5).eau_et_air(1, 1) for sol in TROUS}
    check("à moitié pris par l'eau, les gros trous se lisent 2,5 partout",
          all(abs(v - 2.5) < 1e-9 for v in lues.values()), str(lues))
    brutes = {sol: _terre(sol, 0.5).humidite.at_plot(1, 1) for sol in ("sable", "argile")}
    check("… alors que l'humidité brute les disait différents",
          brutes["argile"] - brutes["sable"] > 0.3, str(brutes))
    check("plus sèche, une terre se lit telle quelle", eau_et_air(0.8, 1.9) == 0.8)


def test_besoin_d_air():
    print("\n[2] argile pleine, argile gorgée, froid")
    check("à 18 °C et au-dessus, la règle d'avant : (eau − 2,3) / 0,7",
          all(abs(manque_air(e, t) - max(0.0, (e - HUM_EXCES) / (3.0 - HUM_EXCES))) < 1e-12
              for e in (1.0, 2.0, 2.3, 2.4, 2.7, 3.0) for t in (18.0, 30.0)))
    froids = [manque_air(3.0, t) for t in (-5.0, 4.0, 8.0, 18.0)]
    check("plus il fait froid, moins l'air manque", froids == sorted(froids) and froids[0] > 0.0,
          " ".join(f"{v:.2f}" for v in froids))
    pleine = _terre("argile", 0.0)
    check("une argile pleine est au-delà de l'ancien seuil",
          pleine.humidite.at_plot(1, 1) > 2.2, f"{pleine.humidite.at_plot(1, 1):.2f} sur 3")
    check("argile pleine à 20 °C : personne n'étouffe",
          _vivre("argile", 0.0, 20.0)[:2] == (0.0, 0.0))
    chaud, froid = _vivre("argile", 0.9, 20.0), _vivre("argile", 0.9, 4.0)
    check("argile gorgée à 20 °C : elles étouffent et perdent des racines",
          chaud[0] > 0.3 and chaud[1] > 0.1, f"mémoire {chaud[0]:.2f}, racines {chaud[1]:.2f}")
    check("la même à 4 °C : bien moins", froid[0] < chaud[0] / 4 and froid[1] < chaud[1] / 4,
          f"mémoire {froid[0]:.2f}, racines {froid[1]:.2f}")
    memes = [_vivre(sol, 0.7, 20.0) for sol in ("sable", "terre", "argile")]
    check("sable, terre et argile étouffent pareil à gros trous pareils",
          all(abs(a - b) < 1e-9 for m in memes for a, b in zip(m[:2], memes[0][:2])),
          " ".join(f"{m[0]:.3f}" for m in memes))


def test_lecteurs():
    print("\n[3] prélèvement, bilan et terre hors tuile")
    for part in (0.0, 0.5, 1.0):
        facteurs = []
        for sol in ("sable", "argile"):
            eco = _terre(sol, part)
            eco.structure_sol.fill(0.8)
            facteurs.append(eco.facteurs_sol(1, 1).asphyxie)
        check(f"gros trous à {part:.0%} : les racines prennent pareil en sable et en argile",
              abs(facteurs[0] - facteurs[1]) < 1e-9, f"{facteurs[0]:.3f}")
    check("bilan : « noyé » à 20 °C dès 80 % des gros trous, dans le sable aussi",
          [_vivre(s, 0.8, 20.0, 1)[2] for s in ("sable", "argile")] == ["noyé"] * 2)
    check("… et pas dans une argile pleine", _vivre("argile", 0.0, 20.0, 1)[2] != "noyé")

    eng, _ = _monde([(0, 0)], [])
    sol = sous_sol_du_monde(eng.game_state)
    cellule = sol.cellule(0, 40)                          # loin de la tuile : hors tuile
    terre = sol.hors[cellule - len(sol.lieux)]
    cc, trous = CAPACITE_CHAMP["terre"], TROUS["terre"]
    lus = []
    for part in (0.0, 0.8):
        terre["eau"] = en_h(1.0 + part * trous, cc, 1.0, trous)
        lus.append(sol.facteurs(cellule).asphyxie)
    structure = STRUCTURE_INIT_PAR_SOL["terre"]
    check("hors tuile : la même échelle, avec la réserve d'une terre ordinaire",
          lus == [facteur_asphyxie(2.0, structure), facteur_asphyxie(eau_et_air(
              en_h(1.0 + 0.8 * trous, cc, 1.0, trous), cc), structure)] and lus[1] < lus[0],
          f"{lus[0]:.3f} → {lus[1]:.3f}")


def test_pots():
    print("\n[4] pots et bacs")
    tuile = _terre("argile", 0.0)
    pot = make_container("pot", "terreau", 10.0, 25.0, 25.0)
    bac = make_container("bac", "terre_jardin", 200.0, 25.0, 25.0, tile_eco=tuile, tile_rc=(0, 0))
    for h in (0.7, 2.1, 2.45, 2.9):
        for ctn in (pot, bac):
            ctn.eco.humidite.fill(h)
        check(f"à {h} sur 3, un pot et un bac lisent {h}",
              pot.eco.eau_et_air(0, 0) == bac.eco.eau_et_air(0, 0) == h)
    pot.eco.structure_sol.fill(1.0)
    check("le prélèvement du pot aussi",
          pot.eco.facteurs_sol(0, 0).asphyxie == facteur_asphyxie(2.9, 1.0) < 1.0)
    cc = capacite_champ(tuile, 0, 0)
    check("la tuile sous le bac garde l'échelle commune",
          bac.tile_eco.eau_et_air(0, 0) == eau_et_air(tuile.humidite.at_plot(0, 0), cc) <= 2.0)


def main() -> int:
    for t in (test_echelle, test_besoin_d_air, test_lecteurs, test_pots):
        t()
    print(f"\n[test_air_racines] {sum(_results)}/{len(_results)}")
    return 0 if all(_results) else 1


if __name__ == "__main__":
    sys.exit(main())
