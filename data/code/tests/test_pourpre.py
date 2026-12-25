"""
SYMBIOSE — tests/test_pourpre.py
La TERRE FROIDE et les FEUILLES POURPRES (nourriture et racines ②, DEC-28, exigence EX-20).
Conception : `docs/champs/sol/conception_nourriture_racines.md`, points 5 et 6.

  A. Rampe   : ce que la terre laisse prendre de son phosphore selon sa température.
  B. Où      : le phosphore du haut seul, à la prise comme au ressenti ; hors tuile, la
               moyenne des tuiles ; jamais dans un pot.
  C. Mémoire : elle part de la première mesure, glisse, et s'oublie avec les feuilles.
  D. Cause   : terre froide ou terre pauvre, sans jamais contredire le signe.
  E. EX-20   : plantains sortis d'hiver, en terre riche et en terre pauvre, vingt semaines.

Lancement (depuis data/code/) :  python3 -m tests.test_pourpre
"""
import sys
from copy import deepcopy

from bancs.base import build_banc_tile, monde
from bancs.sous_sol import _installee
from fields import init_eco
from fields.ecofields.nutriments import equilibre_roche
from fields.sous_sol import mineraux as M
from fields.sous_sol import ouvrir_haut, sous_sol_du_monde
from plants import AppleTree, Clover, Tomato
from plants.species import PlantainLanceole
from sim.engine import Engine
from sim.engine.prelevement import MEMOIRE_PHOSPHORE, retenir_phosphore
from sim.nutrition_plante import nutrition_plante
from sim.semiologie import cause_pourpre, leaf_symptoms, pourpre
from sim.signes_corpus import VOIX_POURPRE
from world import Tile
from world.container import make_container, planter_dans

_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail else ""))


def _monde(*temperatures, espece=Clover):
    """Une tuile 6 × 6 par température, séparées d'une allée, `espece` au milieu de la
    première."""
    tiles, ecos = [], {}
    for i, t in enumerate(temperatures):
        tid = f"T{i}"
        tiles.append(Tile(tile_id=tid, soil_type="terre", grid_rows=6, grid_cols=6,
                          origin_x_cm=350.0 * i))
        ecos[tid] = init_eco(tid, 6, 6, humidite=1.2, microbiome=0.3, soil_type="terre")
        ecos[tid].temperature_sol.fill(t)
    plante = tiles[0].add_plant(espece, 3, 3)
    plante.current_stage = 1
    eng = Engine({"tiles": tiles, "eco": ecos, "scores": {}, "current_player": "j",
                  "week": 14, "log": [], "seed": 42})
    return eng, ecos["T0"], plante


def _somme(grille) -> float:
    return sum(map(sum, grille))


def test_rampe():
    print("\n[A] la rampe")
    lus = [M.prise_a_froid(t) for t in (-8.0, 5.0, 9.0, 13.0, 30.0)]
    check("0,3 jusqu'à 5 °C, 1 dès 13 °C, à mi-chemin à 9 °C",
          all(abs(a - b) < 1e-12 for a, b in zip(lus, (0.3, 0.3, 0.65, 1.0, 1.0))), lus)


def test_ou():
    print("\n[B] où le froid agit")
    pris, lu = {}, {}
    for t in (20.0, 2.0):
        eng, eco, plante = _monde(t)
        champs = (eco.n.data, eco.p.data, eco.k.data, eco.mineraux[0][1], eco.mineraux[1][1])
        avant = [_somme(g) for g in champs]
        eng._prelever([[]], "ete", 14)
        pris[t] = [a - _somme(g) for a, g in zip(avant, champs)]
        lu[t] = plante.nutrition_sentie
    check("à la prise : trois fois moins de phosphore du haut",
          abs(pris[2.0][1] / pris[20.0][1] - 0.3) < 1e-9,
          f"{pris[20.0][1]:.5f} → {pris[2.0][1]:.5f}")
    check("… ni l'azote, ni le potassium, ni le phosphore du dessous ne changent",
          all(abs(pris[2.0][i] - pris[20.0][i]) < 1e-12 for i in (0, 2, 3, 4)))
    froide, douce = lu[2.0], lu[20.0]
    check("au ressenti : moins de phosphore, même azote, même potassium",
          froide[2][1] < 0.6 * douce[2][1]
          and all(abs(froide[2][i] - douce[2][i]) < 1e-3 for i in (0, 2)),
          f"phosphore {douce[2][1]:.2f} → {froide[2][1]:.2f}")
    froide, douce = (nutrition_plante(p, eco) for _, eco, p in (_monde(2.0), _monde(20.0)))
    check("la même terre une fois douce : ce que lit la plante au chaud",
          froide[3] == douce[3] == douce[2][1] > froide[2][1],
          f"{froide[3]:.3f} et {douce[2][1]:.3f}")

    eng, eco, _ = _monde(2.0, 20.0)
    sol = sous_sol_du_monde(eng.game_state)
    allee = sol.cellule(2, 6)
    check("l'allée : la moyenne des tuiles", abs(sol.froid(allee) - 0.65) < 1e-12
          and sol.richesse(allee)[-1] == sol.froid(allee), sol.froid(allee))
    for e in eng.game_state["eco"].values():
        e.temperature_sol.fill(20.0)
    sol.avancer_semaine(None)
    check("… qui suit la semaine", sol.froid(allee) == 1.0)

    pot = make_container("pot", "terreau", 10.0, 125.0, 125.0)
    plante = planter_dans(pot, Tomato)
    lus = []
    for t in (20.0, 2.0):
        pot.eco.temperature_sol.fill(t)
        lus.append(nutrition_plante(plante, pot.eco))
    check("un pot n'est pas freiné", lus[0] == lus[1])
    for semaine in range(1, 5):
        pot.tick("printemps", 42, semaine)
    check("… et ne montre pas de pourpre", plante.phosphore_memoire is None
          and pourpre(plante, pot.eco, None) == 0.0 and cause_pourpre(plante) is None)


def test_memoire():
    print("\n[C] la mémoire")
    eng, eco, plante = _monde(2.0)
    # Sans champignons des racines, comme avant eux : avec, elle est si peu pourpre au départ
    # (0,48) qu'une seule semaine de plein phosphore la ferait reverdir.
    eco.reseaux["racines"] = [[0.0] * eco.cols for _ in range(eco.rows)]
    check("jamais mesurée : rien à voir",
          pourpre(plante, None, None) == 0.0 and cause_pourpre(plante) is None)
    eng._prelever([[]], "ete", 14)
    premiere = plante.nutrition_sentie[2][1], plante.nutrition_sentie[3]
    check("elle part de la première mesure", plante.phosphore_memoire == premiere, premiere)
    plante.nutrition_sentie = (1.0, None, (1.0, 1.0, 1.0), 1.0)
    retenir_phosphore(plante, "ete", 15)
    attendu = premiere[0] + (1.0 - premiere[0]) * MEMOIRE_PHOSPHORE
    check("puis glisse d'un tiers de l'écart par semaine",
          abs(plante.phosphore_memoire[0] - attendu) < 1e-12)
    check("une feuille pourpre ne reverdit pas en une semaine",
          pourpre(plante, None, None) > 0.0)
    plante.nutrition_sentie = (1.0, None, None, None)       # stade qui ne demande rien
    for semaine in range(16, 26):
        retenir_phosphore(plante, "ete", semaine)
    check("rien demandé, rien ne manque : elle reverdit", pourpre(plante, None, None) == 0.0)

    eng, eco, arbre = _monde(2.0, espece=AppleTree)
    eng._prelever([[]], "automne", 27)
    check("le pommier a ses feuilles : il rougit", pourpre(arbre, eco, None) > 0.0)
    eng._prelever([[]], "hiver", 45)
    check("elles sont tombées : plus rien", arbre.phosphore_memoire is None
          and pourpre(arbre, eco, None) == 0.0)
    eng, eco, plante = _monde(2.0)
    plante.feuillage = 0.0
    eng._prelever([[]], "ete", 14)
    check("tout mangé : plus rien non plus", pourpre(plante, eco, None) == 0.0)


def test_cause():
    print("\n[D] la cause")
    causes = {}
    for nom, t, part in (("riche et froide", 2.0, 1.0), ("pauvre et douce", 20.0, 0.1),
                         ("pauvre et froide", 2.0, 0.1), ("riche et douce", 20.0, 1.0)):
        eng, eco, plante = _monde(t)
        eco.p.fill(part * equilibre_roche("terre")[1])
        eng._prelever([[]], "ete", 14)
        causes[nom] = cause_pourpre(plante)
    check("froide, pauvre, pauvre même au froid, rien",
          list(causes.values()) == ["froid", "pauvre", "pauvre", None], causes)
    check("chaque cause a sa phrase", set(VOIX_POURPRE) == set(causes.values()) - {None})
    # Du compost en juillet sur une terre vidée : la plante reverdit sans qu'on accuse le froid.
    eng, eco, plante = _monde(20.0)
    eco.p.fill(0.0)
    vues = []
    for semaine in range(14, 24):
        if semaine == 16:
            eco.p.fill(2.0)
        eng._prelever([[]], "ete", semaine)
        vues.append(cause_pourpre(plante))
    check("une terre qu'on nourrit : « pauvre » puis rien, jamais « froid »",
          vues[0] == "pauvre" and vues[-1] is None and "froid" not in vues, vues)
    avant = deepcopy(plante.phosphore_memoire)
    for _ in range(3):
        leaf_symptoms(plante, eco, "ete")
    check("lire le signe n'écrit rien", plante.phosphore_memoire == avant)


# --- EX-20 ---------------------------------------------------------------------------
PLANTAINS = [(r, c) for r in (1, 4, 6) for c in (1, 4, 7)]
PAUVRE = 0.1              # part de l'équilibre ; au jardin, le haut tombe à 0 à 0,4 en deux ans


def _deux_carres(graine):
    """Neuf plantains en terre franche à l'équilibre, neuf dans la même, vidée de son
    phosphore en haut (le milieu et le fond gardent le leur). La terre sort de l'hiver, à
    0 °C, comme au jardin en mars : ouverte à 11 °C, elle est déjà trop douce."""
    tiles, ecos = [], {}
    for i, (nom, part) in enumerate((("RICHE", 1.0), ("PAUVRE", PAUVRE))):
        tile, eco = build_banc_tile(nom, "terre", 8, 10, 200.0 + 550.0 * i, 1550.0,
                                    humidite=1.2, microbiome=0.3, temperature_sol=0.0,
                                    p=part * equilibre_roche("terre")[1])
        ouvrir_haut(eco)
        for place in PLANTAINS:
            _installee(tile, PlantainLanceole, place, 1.0).current_stage = 1
        tiles.append(tile)
        ecos[nom] = eco
    tiles, ecos, house, _ = monde(tiles, ecos)
    return Engine({"tiles": tiles, "eco": ecos, "scores": {}, "current_player": "j",
                   "week": 1, "log": [], "house": house, "seed": graine, "feral_off": True})


def test_ex20():
    print("\n[E] EX-20 : pourpres au printemps froid, reverdis en terre riche seulement")
    for graine in (42, 7, 2026):
        eng = _deux_carres(graine)
        suivi = {"RICHE": [], "PAUVRE": []}          # par semaine : (vivants, pourpres, causes)
        for _ in range(19):
            eng.tick_semaine()
            for tile in eng.tiles:
                vivants = [p for p in tile.plants if p.is_alive]
                causes = [cause_pourpre(p) for p in vivants]
                suivi[tile.tile_id].append((len(vivants), sum(c is not None for c in causes),
                                            set(causes) - {None}))
        riche, pauvre = suivi["RICHE"], suivi["PAUVRE"]      # indice 0 = l'écran en semaine 2
        fin = next(i + 2 for i, (_, n, _) in enumerate(riche) if n == 0)
        check(f"graine {graine}, terre riche : tous pourpres, puis plus aucun",
              riche[0][0] == riche[0][1] == len(PLANTAINS) and fin <= 8
              and all(n == 0 for _, n, _ in riche[fin - 2:]), f"verts dès la semaine {fin}")
        check("… et c'est le froid", set().union(*(c for *_, c in riche)) == {"froid"})
        check("terre pauvre : tous pourpres encore en semaine 20, et c'est la terre",
              pauvre[-1][0] == pauvre[-1][1] == len(PLANTAINS)
              and set().union(*(c for *_, c in pauvre)) == {"pauvre"})


def main() -> int:
    print("=== test_pourpre ===")
    for test in (test_rampe, test_ou, test_memoire, test_cause, test_ex20):
        test()
    rates = [n for n, ok in _results if not ok]
    print(f"\n=== test_pourpre : {len(_results) - len(rates)}/{len(_results)} OK ===")
    return 1 if rates else 0


if __name__ == "__main__":
    sys.exit(main())
