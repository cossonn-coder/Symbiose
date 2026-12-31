"""
SYMBIOSE — tests/test_moustique_a_sec.py
Pas d'eau, pas de moustique (petits correctifs ①, D210 a).

Un sol qui a eu des flaques garde longtemps `marais_memory`. Le moustique ne lit que la
lame d'eau : il quitte la flaque séchée, même si la mémoire reste haute. La libellule, elle,
lit encore la mémoire pour son habitat (la mare qui baisse la retient).

Usage (depuis data/code/) : python3 -m tests.test_moustique_a_sec
"""
import sys

from calendrier import W_SOLSTICE_ETE
from fields import init_eco
from fields.ecofields.constants import SEUIL_FLAQUE
from fields.population.perception import SEUIL_PRESENCE
from fields.population.resources import (_eau_stagnante_grid, _lame_habitat_grid,
                                         _mare_habitat_grid)
from world import Tile

SEMAINES_APRES_EAU = 3      # au-delà, plus un moustique visible (attendu du kickoff)

_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail else ""))


def test_flaque_sechee():
    print("\n[1] flaque d'été, puis le sol sèche : les moustiques partent avec l'eau")
    eco = init_eco("A", 6, 8, humidite=1.5, fertilite=1.0, microbiome=0.3, soil_type="argile")
    tile = Tile(tile_id="A", soil_type="argile")
    eco.temperature.fill(20.0)
    mous = eco.populations["moustique"]

    def semaine(lame):
        eco.eau_surface.fill(lame)
        eco.marais_memory.fill(0.9)      # le sol se souvient d'un long hiver de flaques
        eco.tick_populations(tile, [], week_in_year=W_SOLSTICE_ETE)
        return max(max(rang) for rang in mous.data)

    for _ in range(15):
        avec_eau = semaine(SEUIL_FLAQUE + 0.5)
    check("tant que l'eau dort, on voit des moustiques", avec_eau >= SEUIL_PRESENCE,
          f"densité {avec_eau:.3f}")
    a_sec = [semaine(0.0) for _ in range(SEMAINES_APRES_EAU + 12)][SEMAINES_APRES_EAU:]
    check(f"plus un seul après {SEMAINES_APRES_EAU} semaines à sec, en plein été",
          max(a_sec) < SEUIL_PRESENCE, f"densité max {max(a_sec):.3f}, seuil {SEUIL_PRESENCE}")


def test_qui_lit_la_memoire():
    print("\n[2] à sec, mémoire pleine : rien pour le moustique, un habitat pour la libellule")
    eco = init_eco("A", 3, 3)
    eco.marais_memory.fill(1.0)
    check("ressource du moustique nulle", max(map(max, _eau_stagnante_grid(eco, None, []))) == 0.0)
    check("habitat du moustique nul", max(map(max, _lame_habitat_grid(eco, None, []))) == 0.0)
    check("habitat de la libellule conservé", min(map(min, _mare_habitat_grid(eco, None, []))) > 0.0)


if __name__ == "__main__":
    test_flaque_sechee()
    test_qui_lit_la_memoire()
    ko = [n for n, ok in _results if not ok]
    print(f"\n[test_moustique_a_sec] {len(_results) - len(ko)}/{len(_results)} OK")
    sys.exit(1 if ko else 0)
