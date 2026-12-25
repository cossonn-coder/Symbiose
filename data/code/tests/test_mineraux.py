"""
SYMBIOSE — tests/test_mineraux.py
Les MINÉRAUX sur trois étages (nourriture et racines ①) : ce que l'eau et la roche en font,
et ce que les plantes en tirent. Conception : `docs/champs/sol/
conception_nourriture_racines.md`, points 1 à 4 et 9.

  A. Bilan     : ce qui part du haut arrive au milieu ; ce qui sort par le fond est compté.
  B. Retour    : la roche rend, de plus en plus lentement en descendant, jamais au-dessus.
  C. Racines   : chacune se sert à son étage ; une terre vidée en haut nourrit encore l'arbre.
  D. Dessus    : acidité et champignons du haut ne comptent que pour les racines du haut.
  E. Hors tuile: l'allée pauvre se sent, la forêt riche aussi.
  F. Outils    : bêche et grelinette n'écrivent rien sous 20 cm.
  G. Pots      : ni dépôt, ni lecture au milieu.

Le service lui-même (prorata, ordre des plantes) : `tests/test_sous_sol.py`.

Lancement (depuis data/code/) :  python3 -m tests.test_mineraux
"""
import sys
from copy import deepcopy

import fields.ecofields.matiere_organique as MO
import fields.sous_sol.eau as E
from fields import init_eco
from fields.ecofields.constants import RECHARGE
from fields.sous_sol import mineraux as M
from fields.sous_sol import sous_sol_du_monde
from plants import AppleTree, Clover, Tomato
from sim import vigueur as V
from sim.actions.gestes import becher, grelinette
from sim.engine import Engine
from sim.nutrition_plante import nutrition_plante
from sim.vigueur_plante import qi_local
from sim.weather import weather_at
from world import Tile
from world.container import make_container, planter_dans

SOLS = ("terre", "argile", "sable")
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail else ""))


def _somme(grille) -> float:
    return sum(map(sum, grille))


def _stocks(eco) -> list:
    """[[N, P, K] du haut, du milieu, du fond], sur toute la tuile."""
    return [[_somme(g.data) for g in (eco.n, eco.p, eco.k)]] + [
        [_somme(g) for g in etage] for etage in eco.mineraux]


def _monde(espece=None, r=3, c=3, ceinture=None, sol="terre", **init):
    """Une tuile 6 × 6 seule, `espece` adulte en (r, c)."""
    tile = Tile(tile_id="T0", soil_type=sol, grid_rows=6, grid_cols=6)
    eco = init_eco("T0", 6, 6, humidite=1.2, microbiome=0.3, soil_type=sol, **init)
    plante = None
    if espece is not None:
        plante = tile.add_plant(espece, r, c)
        plante.current_stage = min(2, len(espece.growth_stages) - 1)
        if espece is AppleTree:
            plante.age_years = 12.0
    gs = {"tiles": [tile], "eco": {"T0": eco}, "scores": {}, "current_player": "j",
          "week": 14, "log": [], "seed": 42}
    if ceinture is not None:
        gs["ceinture"] = ceinture
    return Engine(gs), eco, plante


def test_bilan():
    print("\n[A] bilan, sans plante ni retour de la roche")
    vrais, vus = (E.descendre, MO.deposer), {"sorti": [0.0] * 3, "verse": [0.0] * 3}

    def descendre(*a):
        perdus = vrais[0](*a)
        vus["sorti"] = [x + y for x, y in zip(vus["sorti"], perdus)]
        return perdus

    def deposer(mineraux, r, c, emportes):
        vus["verse"] = [x + y for x, y in zip(vus["verse"], emportes)]
        vrais[1](mineraux, r, c, emportes)

    E.descendre, MO.deposer = descendre, deposer
    try:
        for sol in SOLS:
            eco = init_eco(f"B-{sol}", 4, 4, humidite=1.2, soil_type=sol)
            for champ in (eco.om_stable, eco.om_active):     # pas de minéral neuf : pas d'humus
                champ.fill(0.0)
            vus.update(sorti=[0.0] * 3, verse=[0.0] * 3)
            depart, pire = _stocks(eco), 0.0
            for semaine in range(1, 105):
                haut = _stocks(eco)[0]
                deja = list(vus["verse"])
                eco.tick_hydrology(semaine=(semaine - 1) % 52 + 1,
                                   evenement=weather_at(42, semaine).kind)
                eco.tick_decomposition(recharge_roche=False)
                apres = _stocks(eco)
                pire = max([pire] + [abs((a - b) - (v - d)) for a, b, v, d in
                                     zip(haut, apres[0], vus["verse"], deja)])
            fin = _stocks(eco)
            check(f"{sol} : ce qui part du haut arrive au milieu", pire < 1e-9 and
                  min(vus["verse"]) > 0.0, "N, P, K versés "
                  + " / ".join(f"{x:.2f}" for x in vus["verse"]))
            ecart = max(abs(sum(e[i] for e in depart) - sum(e[i] for e in fin) - vus["sorti"][i])
                        for i in range(3))
            check(f"{sol} : départ = reste + sorti par le fond", ecart < 1e-9,
                  "N, P, K sortis " + " / ".join(f"{x:.2f}" for x in vus["sorti"]))
            check(f"{sol} : azote et potassium sortent, le phosphore reste",
                  vus["sorti"][0] > 0.0 and vus["sorti"][2] > 0.0 == vus["sorti"][1])
    finally:
        E.descendre, MO.deposer = vrais

    eco = init_eco("S", 2, 2, soil_type="terre")
    avant = deepcopy(eco.mineraux)
    eco.tick_decomposition(recharge_roche=False)
    check("sans eau qui descend, rien ne bouge dessous", eco.mineraux == avant)


def test_retour():
    print("\n[B] retour lent")
    eco = init_eco("R", 2, 2, soil_type="argile")
    depart = deepcopy(eco.mineraux)
    check("à sa naissance, chaque étage est à sa réserve : il n'en bouge pas",
          M.revenir(eco.mineraux, "argile") is None and eco.mineraux == depart)
    M.remplir(eco.mineraux, 0.0, 0.0, 0.0)
    eco.n.fill(0.0)
    eco.tick_decomposition()
    n_haut = eco.n.at_plot(0, 0) / 0.9                      # l'argile porte 0,9 d'azote
    parts = [[grille[0][0] / d[0][0] for grille, d in zip(etage, dep)]
             for etage, dep in zip(eco.mineraux, depart)]
    check("vidés, le milieu puis le fond reviennent de plus en plus lentement",
          abs(n_haut - RECHARGE["N"]) < 1e-3 and all(
              abs(x - t) < 1e-12 for p, taux in zip(parts, M.RETOUR) for x, t in zip(p, taux))
          and n_haut > parts[0][0] > parts[1][0],
          f"azote : {n_haut:.3f} / {parts[0][0]:.3f} / {parts[1][0]:.3f} de l'écart par semaine")
    M.remplir(eco.mineraux, 5.0, 5.0, 5.0)
    M.revenir(eco.mineraux, "argile")
    check("un étage enrichi n'est pas rabattu", _somme(eco.mineraux[0][0]) == 20.0)


def test_racines():
    print("\n[C] chacun se sert à son étage")
    for espece in (Clover, AppleTree):
        eng, eco, plante = _monde(espece)
        eng._prelever([[]], "ete", 14)
        avant = nutrition_plante(plante, eco)[2][1]
        for champ in (eco.n, eco.p, eco.k):
            champ.fill(0.0)
        dessous = nutrition_plante(plante, eco)[2][1]
        qi = qi_local(plante, eco)
        M.remplir(eco.mineraux, 0.0, 0.0, 0.0)
        check(f"{espece.name} : le dessus vidé, il lui reste ce que le milieu et le fond donnent",
              avant > dessous > 0.0 and qi > 0.0
              and nutrition_plante(plante, eco)[2][1] < dessous
              and qi_local(plante, eco) < qi,
              f"phosphore {avant:.2f} → {dessous:.2f}")
        if espece is Clover:
            trefle = dessous / avant
    check("l'arbre, plus profond, y perd moins que l'herbe", dessous / avant > trefle,
          f"garde {dessous / avant:.0%} contre {trefle:.0%}")

    # La roche dès 20 cm arrête les racines : rien n'est pris dessous.
    for profil, attendu in ((("terre",) * 3, True), (("terre", "roche", "roche"), False)):
        eng, eco, plante = _monde(AppleTree, profil=profil)
        avant = _stocks(eco)
        eng._prelever([[]], "ete", 14)
        pris = [[a - b for a, b in zip(x, y)] for x, y in zip(avant, _stocks(eco))]
        check("l'arbre prend " + ("aux trois étages" if attendu else "en haut seul sur la roche"),
              pris[0][1] > 0.0 and all((x > 0.0) == attendu for x in pris[1] + pris[2]),
              "phosphore " + " / ".join(f"{e[1]:.5f}" for e in pris))


def test_dessus():
    print("\n[D] ce qui ne compte que pour les racines du haut (DEC-43)")
    pris = {}
    for ph in (6.8, 4.5):
        eng, eco, _ = _monde(AppleTree)
        eco.ph.fill(ph)
        avant = _stocks(eco)
        eng._prelever([[]], "ete", 14)
        pris[ph] = [a[1] - b[1] for a, b in zip(avant, _stocks(eco))]
    check("une terre acide freine la prise de phosphore en haut, pas dessous",
          pris[4.5][0] < 0.5 * pris[6.8][0]
          and all(abs(a - b) < 1e-12 for a, b in zip(pris[4.5][1:], pris[6.8][1:])),
          f"haut {pris[6.8][0]:.5f} → {pris[4.5][0]:.5f}, milieu {pris[4.5][1]:.5f}")
    # Le réseau fongique, avec du phosphore partout, puis seulement au milieu et au fond.
    lu = {}
    for en_haut in (True, False):
        for reseau in (0.0, 1.0):
            _, eco, plante = _monde(Clover)
            eco.p.fill(0.3 if en_haut else 0.0)
            eco.reseaux["racines"] = [[reseau] * eco.cols for _ in range(eco.rows)]
            lu[en_haut, reseau] = nutrition_plante(plante, eco)[2][1]
    check("les champignons relaient le phosphore du haut, pas celui du dessous",
          lu[True, 1.0] > lu[True, 0.0] and lu[False, 1.0] == lu[False, 0.0] > 0.0,
          {("haut" if h else "dessous seul"): f"{lu[h, 0.0]:.3f} → {lu[h, 1.0]:.3f}"
           for h in (True, False)})


def test_hors_tuile():
    print("\n[E] terre hors tuile")
    parts = {}
    for nom in ("prairie", "foret", "falaise"):
        eng, eco, plante = _monde(AppleTree, 0, 3, ceinture=[{"cote": 0, "type": nom}])
        parts[nom] = nutrition_plante(plante, eco)[2]
    check("même arbre au bord : la forêt nourrit plus que la prairie, la falaise moins",
          parts["foret"][0] > parts["prairie"][0] > parts["falaise"][0],
          {nom: round(p[0], 3) for nom, p in parts.items()})
    tiles, ecos = [], {}
    for i, x in enumerate((0.0, 350.0)):                    # une allée d'une cellule
        tiles.append(Tile(tile_id=f"T{i}", soil_type="terre", grid_rows=6, grid_cols=6,
                          origin_x_cm=x))
        ecos[f"T{i}"] = init_eco(f"T{i}", 6, 6, humidite=1.2)
    sol = sous_sol_du_monde({"tiles": tiles, "eco": ecos})
    allee = sol.richesse(sol.cellule(2, 6))
    check("l'allée : 0,6 en haut ; dessous, l'écart est moitié moindre",
          abs(allee[0][0] - 0.6) < 1e-12 and abs(allee[1][0] - 0.5 * 0.8) < 1e-12
          and abs(allee[2][2] - 1.2 * 0.8) < 1e-12, [tuple(round(x, 2) for x in e)
                                                     for e in allee[:3]])
    h = sol.hors[-1]
    h["npk_milieu"], h["npk_fond"] = [0.0] * 3, [9.0] * 3
    sol.avancer_semaine(None)
    check("elle se refait lentement au milieu, sans rabattre un fond enrichi",
          abs(h["npk_milieu"][0] - 0.022 * 0.4) < 1e-12 and h["npk_fond"] == [9.0] * 3)


def test_outils():
    print("\n[F] les outils ne touchent que le dessus")
    for geste in (becher, grelinette):
        eng, eco, _ = _monde()
        gs = eng.game_state
        V.ensure_player(gs, "j")
        avant = deepcopy((eco.mineraux, eco.mm_milieu, eco.mm_fond))
        structure = eco.structure_sol.at_plot(2, 2)
        fait = geste(gs, "j", eco, 2, 2)
        check(f"{geste.__name__} : le haut change, ni le milieu ni le fond",
              fait and eco.structure_sol.at_plot(2, 2) != structure
              and (eco.mineraux, eco.mm_milieu, eco.mm_fond) == avant)


def test_pots():
    print("\n[G] pots")
    pot = make_container("pot", "terreau", 10.0, 125.0, 125.0)
    plante = planter_dans(pot, Tomato)
    avant, azote = deepcopy(pot.eco.mineraux), pot.eco.n.at_plot(0, 0)
    pot.eco.n.fill(0.3)
    lu = nutrition_plante(plante, pot.eco)
    pot.eco.n.fill(azote)
    for semaine in range(1, 9):
        pot.tick("ete", 42, semaine)
    check("huit semaines : rien n'est versé ni pris sous le pot", pot.eco.mineraux == avant)
    check("… alors que son eau a bien coulé", pot.eco.drainage_last.at_plot(0, 0) > 0.0)
    vide = make_container("pot", "terreau", 10.0, 125.0, 125.0)
    seule = planter_dans(vide, Tomato)
    vide.eco.n.fill(0.3)
    M.remplir(vide.eco.mineraux, 0.0, 0.0, 0.0)
    check("ses racines ne lisent que sa terre", nutrition_plante(seule, vide.eco) == lu
          and abs(lu[2][0] - 0.3) < 1e-12, lu[2])


def main() -> int:
    print("=== test_mineraux ===")
    for test in (test_bilan, test_retour, test_racines, test_dessus, test_hors_tuile,
                 test_outils, test_pots):
        test()
    rates = [n for n, ok in _results if not ok]
    print(f"\n=== test_mineraux : {len(_results) - len(rates)}/{len(_results)} OK ===")
    return 1 if rates else 0


if __name__ == "__main__":
    sys.exit(main())
