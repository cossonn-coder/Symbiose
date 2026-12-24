"""
SYMBIOSE — tests/test_soif_air.py
LA SOIF DE L'AIR SUIT LE TEMPS QU'IL FAIT (sprint « l'air qui sèche » ①, `sim/soif_air.py`).
Conception : `docs/champs/sol/conception_air_qui_seche.md`, §2 points 1 à 3.

  1. TERRE NUE — une semaine chaude la sèche plus vite, un ciel couvert la garde (le vent
                 est dans `test_vent`, qui emprunte `terre_nue`) ;
  2. PLANTES   — au vent on boit plus ; un arbre prend le vent plein ; une plante endurcie
                 au sec boit moins ; rien de cela ne donne soif sur le moment ;
  3. NORMALE   — sur trente ans l'air boit autant qu'avant, mais deux étés diffèrent.

Lancement (depuis data/code/) :  python3 -m tests.test_soif_air
"""
import re
import sys

import sim.engine.boucle as boucle
from fields import init_eco
from fields.sous_sol import sous_sol_du_monde
from fields.sous_sol.eau import RYTHME, etp, ouvrir_haut, part_reserve, vent_seche
from plants import Tomato
from sim.engine.boire import boire
from sim.soif_air import VENT_AU_SOL, soif_de_lair
from sim.weather import CALME, weather_state
from sim.wind import WindState, wind_at
from tests.test_sous_sol import _monde, _pommier
from world import Tile

_results = []


def check(nom, vrai, detail=""):
    _results.append(bool(vrai))
    print(f"  {'✅' if vrai else '❌'} {nom}" + (f" — {detail}" if detail else ""))


def _semaine(vent=0.3, t_air=17.0, nuages=0.5, espece=None) -> tuple[float, str]:
    """UNE semaine de mai du tick entier, sans averse, sur une petite tuile pleine d'eau :
    (part de réserve perdue par le haut au coin, journal). Tuiles jumelles : seul le ciel
    annoncé à la boucle change ; la normale, elle, lit toujours le vrai ciel de la graine."""
    eco = init_eco("N", 6, 6)
    ouvrir_haut(eco)                               # réserve pleine
    tuile = Tile(tile_id="N", soil_type="terre", grid_rows=6, grid_cols=6)
    if espece is not None:
        tuile.add_plant(espece, 3, 3)
    monde = {"tiles": [tuile], "eco": {"N": eco}, "week": 8, "seed": 42}
    vrais = boucle.weather_state, boucle.wind_at
    boucle.weather_state = lambda *_: (CALME, t_air, nuages)
    boucle.wind_at = lambda *_: WindState(force=vent, direction=0.0)
    try:
        boucle.Engine(monde).tick_semaine()
    finally:
        boucle.weather_state, boucle.wind_at = vrais
    return 1.0 - part_reserve(eco, 0, 0), "\n".join(monde["log"])


def terre_nue(**ciel) -> float:
    """Part de réserve perdue par la terre nue sous ce ciel (`vent`, `t_air`, `nuages`)."""
    return _semaine(**ciel)[0]


def test_terre_nue():
    print("\n[1] terre nue")
    doux, chaud = terre_nue(), terre_nue(t_air=30.0)
    check("une semaine de canicule la sèche plus vite", chaud > 1.2 * doux > 0.0,
          f"perdu {doux:.3f} à 17 °C, {chaud:.3f} à 30 °C")
    clair, couvert = terre_nue(nuages=0.0), terre_nue(nuages=1.0)
    check("un ciel couvert la garde", clair > 1.2 * couvert > 0.0,
          f"perdu {clair:.3f} à ciel clair, {couvert:.3f} sous les nuages")


def _bu(au_pied=0.0, arbre=False, endurcie=0.0):
    """(mm bus, eau reçue) d'une plante seule, vent de la masse d'air à force 1."""
    eng, plantes = _monde([(0, 0)], [] if arbre else [(0, Tomato, 2, 2)])
    plante = _pommier(eng, 0, 2, 2) if arbre else plantes[0]
    plante.drought_memory = endurcie
    eco = eng.game_state["eco"]["T0"]
    eco.vent.fill(au_pied)
    bus = boire(sous_sol_du_monde(eng.game_state), [(eco, [plante])], "ete", 14,
                soif=10.0, vent_force=1.0)
    return bus[id(plante)], plante.eau_recue


def test_plantes():
    print("\n[2] plantes")
    abri, vent = _bu(), _bu(au_pied=1.0)
    check("une herbe au vent boit plus qu'à l'abri",
          abs(vent[0] / abri[0] - vent_seche(1.0)) < 1e-9, f"{abri[0]:.2f} puis {vent[0]:.2f} mm")
    dure = _bu(endurcie=0.8)
    check("une herbe endurcie au sec boit moins", 0.0 < dure[0] < abri[0],
          f"{abri[0]:.2f} puis {dure[0]:.2f} mm")
    check("ni le vent ni l'endurcissement ne donnent soif cette semaine-là",
          abri[1] == vent[1] == dure[1] == 1.0)
    check("un arbre prend le vent plein, pied abrité ou non",
          _bu(arbre=True) == _bu(au_pied=1.0, arbre=True))
    calme, vente, chaude = (float(re.search(r"eau↓([\d.]+)", _semaine(espece=Tomato, **ciel)[1])[1])
                            for ciel in ({"vent": 0.0}, {"vent": 1.0}, {"t_air": 30.0}))
    check("dans le tick aussi, le vent et la chaleur la font boire",
          vente > 1.5 * calme > 0.0 and chaude > calme,
          f"{calme:.2f} mm au calme, {vente:.2f} au vent, {chaude:.2f} à 30 °C")


def test_normale():
    print("\n[3] normale")
    for graine in (42, 7, 2026):
        soifs, moyennes = [], []
        for semaine in range(1, 30 * 52 + 1):
            _, t_air, nuages = weather_state(graine, semaine)
            soifs.append(soif_de_lair(graine, semaine, t_air, nuages)
                         * vent_seche(VENT_AU_SOL * wind_at(graine, semaine).force))
            moyennes.append(etp((semaine - 1) % 52 + 1) * RYTHME)
        rapport, etes = sum(soifs) / sum(moyennes), soifs[13::52]
        check(f"graine {graine} : trente ans de soif valent trente ans d'`etp`, à 3 % près",
              abs(rapport - 1.0) < 0.03, f"× {rapport:.4f}")
        check(f"graine {graine} : la même semaine n'est pas la même d'un été à l'autre",
              max(etes) > 1.2 * min(etes), f"semaine 14 : {min(etes):.1f} à {max(etes):.1f} mm")


if __name__ == "__main__":
    test_terre_nue()
    test_plantes()
    test_normale()
    print(f"\n[test_soif_air] {sum(_results)}/{len(_results)} OK")
    sys.exit(0 if all(_results) else 1)
