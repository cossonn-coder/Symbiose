"""
SYMBIOSE — tests/test_echange.py
L'ÉCHANGE entre les plantes et les champignons du sol (réseaux fongiques ②, DEC-19 à DEC-22).
Conception : `docs/champs/sol/conception_reseaux_fongiques.md`, points 4 à 6. Leur avancée est
dans `tests/test_reseaux.py`.

  A. Paie     : pleine en terre pauvre, un dixième en terre riche, rien sans réseau.
  B. Compte   : ce que le réseau prend, la vie du sol ne le reçoit pas.
  C. Retour   : le réseau des racines donne du phosphore, le champignon du bois non ; un pot
                garde l'ancien calcul ; l'allée compte. Il ne livre que ce qui manque (DEC-53).
  D. Moutarde : elle n'offre rien et ne reçoit rien.
  E. Bois     : il gagne la parcelle d'à côté, tuile voisine comprise, s'il y a du bois mort.
  F. Un an de moutarde ou de blé, puis du plantain (EX-28, EX-29), trois graines.
  G. Le parasite mord un pommier affaibli, jamais un sain (EX-45), trois graines.

Lancement (depuis data/code/) :  python3 -m tests.test_echange
"""
import sys

import tests.test_sous_sol as base
from fields import init_eco
from fields.ecofields import MYCO_P_BONUS, MYCO_P_BONUS_POT
from fields.ecofields.nutriments import equilibre_roche
from fields.sous_sol import gene_du_reseau, reseau_sous_racines, sous_sol_du_monde
from fields.sous_sol import reseaux as R
from plants import AppleTree, Clover, Mustard, Wheat
from plants.physiologie import parametres_bilan
from plants.species import PlantainLanceole
from sim.bilan import K_EXSUD, sucres_sous_terre
from sim.engine import Engine
from sim.engine.prelevement import Partage
from sim.engine.racines import pression_parasite
from sim.nutrition_plante import nourriture_et_echange, nutrition_plante
from sim.semiologie import pourpre
from tests.test_sous_sol import _monde, _pommier, check
from world import Tile
from world.container import make_container, planter_dans

GRAINES = (42, 7, 2026)


def _eco(eng, i=0):
    return eng._eco(eng.tiles[i])


def _poser(eco, nom, valeur):
    eco.reseaux[nom] = [[valeur] * eco.cols for _ in range(eco.rows)]


def test_paie():
    print("\n[A] la paie")
    eng, (trefle, moutarde) = _monde([(0, 0)], [(0, Clover, 3, 3), (0, Mustard, 1, 1)])
    def paie(phosphore, reseau, plante=trefle):
        plante.echange = phosphore, reseau
        total, offert, pris = sucres_sous_terre(plante, 10.0)
        return total / K_EXSUD / 10.0, offert / K_EXSUD / 10.0, pris / K_EXSUD / 10.0
    gene = trefle.gene("mycorhization")
    pauvre, riche, sans = paie(0.3, 0.5), paie(1.5, 0.5), paie(0.3, 0.0)
    check("terre pauvre : une moitié à la terre, l'autre au réseau",
          abs(pauvre[0] - 0.5 - 0.5 * gene) < 1e-12 and pauvre[1] == pauvre[2], pauvre)
    check("terre riche : le dixième", abs(riche[2] - 0.05 * gene) < 1e-12, riche)
    milieu = paie(0.9, 0.5)
    check("entre les deux, une pente", abs(milieu[2] - 0.5 * gene * 0.55) < 1e-12, milieu)
    check("sans réseau : elle offre, rien n'est pris, rien n'est payé",
          sans[1] == pauvre[1] and sans[2] == 0.0 and sans[0] == 0.5, sans)
    check("réseau clairsemé : il prend sa part",
          abs(paie(0.3, 0.1)[2] - pauvre[2] / 2) < 1e-12)
    check("la moutarde n'offre rien, elle paie la moitié",
          paie(0.3, 0.5, moutarde) == (0.5, 0.0, 0.0))
    trefle.echange = None
    check("terre jamais mesurée (pot) : l'ancienne règle",
          sucres_sous_terre(trefle, 10.0) == (K_EXSUD * 10.0 * gene, 0.0, 0.0))

    # Le besoin lit la terre SEULE : ni le réseau, ni un plafond à 1.
    eco = _eco(eng)
    lus = []
    for reseau, p_sol in ((0.0, 0.3), (1.0, 0.3), (1.0, 3.0)):
        _poser(eco, "racines", reseau)
        eco.p.fill(p_sol)
        lus.append(nourriture_et_echange(trefle, eco, {}))
    check("le réseau nourrit, la plante paie toujours autant",
          lus[1][0][2][1] > lus[0][0][2][1] and lus[1][1][0] == lus[0][1][0],
          f"reçu {lus[0][0][2][1]:.2f} → {lus[1][0][2][1]:.2f}, terre {lus[0][1][0]:.2f}")
    check("terre très riche : au-delà de 1, elle le sait", lus[2][1][0] > 1.2 and lus[2][0][2][1] == 1.0,
          f"{lus[2][1][0]:.2f}")


def test_compte():
    print("\n[B] le compte des sucres")
    recu = {}
    for pris in (0.0, 0.2):
        eng, (p,) = _monde([(0, 0)], [(0, Clover, 3, 3)])
        p.part_racinaire, p.sucres_reseau = 0.3 + pris, (0.2, pris)
        avant = sum(map(sum, _eco(eng).microbiome.data))
        eng._exsuder([[]])
        recu[pris] = sum(map(sum, _eco(eng).microbiome.data)) - avant
    check("ce que le réseau prend, la vie du sol ne le reçoit pas",
          recu[0.0] > 0.0 and abs(recu[0.2] - recu[0.0]) < 1e-12, recu)
    eng, (p,) = _monde([(0, 0)], [(0, Clover, 3, 3)])
    for _ in range(6):
        eng.tick_semaine()
    x, (offert, pris) = p.part_racinaire, p.sucres_reseau
    check("en jouant : il prend sa part, jamais plus que l'offre ni que la moitié du tout",
          0.0 < pris <= offert and pris <= x / 2 + 1e-12, f"{pris:.3f} sur {x:.3f}")


def test_retour():
    print("\n[C] ce que le réseau rend")
    def pris(reseau=0.0, bois=0.0, espece=Clover):
        eng, _ = _monde([(0, 0)], [(0, espece, 3, 3)])
        eco = _eco(eng)
        _poser(eco, "racines", reseau)
        eco.mycelium.fill(bois)
        eco.temperature_sol.fill(20.0)
        avant = sum(map(sum, eco.p.data))
        eng._prelever([[]], "ete", 14)
        return avant - sum(map(sum, eco.p.data))
    nu, plein = pris(), pris(reseau=1.0)
    check("pleine terre : jusqu'à deux fois et demie le phosphore du haut",
          abs(plein / nu - (1.0 + MYCO_P_BONUS)) < 1e-9 and MYCO_P_BONUS == 1.5,
          f"× {plein / nu:.2f}")
    check("le champignon du bois n'y donne rien (DEC-19)", pris(bois=1.0) == nu)
    pot = make_container("pot", "terreau", 20.0, 50.0, 50.0)
    planter_dans(pot, Clover)
    lus = []
    for reseau in (0.0, 1.0):
        pot.eco.mycelium.fill(reseau)
        pot.eco.p.fill(3.0)
        lus.append(pot.eco.plant_uptake(0, 0, 1)["p"])
    check("un pot garde l'ancien calcul", abs(lus[1] / lus[0] - 1.0 - MYCO_P_BONUS_POT) < 0.05,
          f"× {lus[1] / lus[0]:.2f}")
    # L'allée : la même plante au bord, avec ou sans réseau sous l'allée.
    eng, (p,) = _monde([(0, 0)], [(0, AppleTree, 3, 5)])
    eco = _eco(eng)
    eco.p.fill(0.1)
    _poser(eco, "racines", 0.0)
    lus = []
    reseau_sous_racines(p, eco)                          # crée ses cellules hors tuile
    for reseau in (0.0, 0.8):
        for h in sous_sol_du_monde(eng.game_state).hors:
            h["reseaux"]["racines"] = reseau
        lus.append((reseau_sous_racines(p, eco), nutrition_plante(p, eco)[2][1]))
    check("sous l'allée aussi, le réseau nourrit l'arbre du bord",
          lus[0][0] == 0.0 < lus[1][0] and lus[1][1] > lus[0][1], lus)


def test_livraison():
    print("\n[C] il ne livre que le phosphore qui manque (DEC-53)")
    _, equilibre, _ = equilibre_roche("terre")
    def terre(part, reseau):
        """Un trèfle dans une terre douce à `part` de l'équilibre aux trois étages."""
        eng, (p,) = _monde([(0, 0)], [(0, Clover, 3, 3)])
        eco = _eco(eng)
        eco.temperature_sol.fill(20.0)
        _poser(eco, "racines", reseau)
        eco.p.fill(part * equilibre)
        for etage in eco.mineraux:
            etage[1][:] = [[part * equilibre] * eco.cols for _ in range(eco.rows)]
        return eng, eco, p
    def demande(part, reseau, mesuree=True):
        """Le phosphore du haut qu'il demande, la semaine d'après sa mesure (ou jamais mesuré)."""
        eng, eco, p = terre(part, reseau)
        if mesuree:
            p.nutrition_sentie, _ = nourriture_et_echange(p, eco, {})
        return sum(d[2] for d in Partage(sous_sol_du_monde(eng.game_state)).demander(p, eco))
    check("rassasiée par la terre : pas un gramme de plus avec un réseau plein",
          demande(2.0, 1.0) == demande(2.0, 0.0) > 0.0)
    check("rassasiée grâce au réseau : son besoin, rien de plus",
          demande(0.8, 1.0) == demande(0.8, 0.0) > 0.0)
    vide, avant = demande(0.0, 1.0), demande(0.0, 1.0, mesuree=False)
    check("affamée : autant qu'avant DEC-53, deux fois et demie son besoin",
          vide == avant and abs(vide / demande(0.0, 0.0) - 1.0 - MYCO_P_BONUS) < 1e-9,
          f"× {vide / demande(0.0, 0.0):.2f}")
    lus = [demande(part, 0.5) / demande(part, 0.0) for part in (0.0, 0.2, 0.4, 0.6, 1.0)]
    check("entre les deux, de moins en moins", lus == sorted(lus, reverse=True)
          and len(set(lus)) == 5 and lus[-1] == 1.0, " ".join(f"{x:.2f}" for x in lus))
    # Et dans le tick, étape 8 entière : la terre riche se vide aussi lentement avec que sans.
    pris = []
    for reseau in (0.0, 1.0):
        eng, eco, _ = terre(2.0, reseau)
        eng._prelever([[]], "ete", 14)                   # la première semaine le mesure
        avant = sum(map(sum, eco.p.data))
        eng._prelever([[]], "ete", 15)
        pris.append(avant - sum(map(sum, eco.p.data)))
    check("en jouant : une terre riche ne se vide pas plus vite sous un réseau plein",
          abs(pris[1] / pris[0] - 1.0) < 1e-9, f"{pris[1]:.4f} contre {pris[0]:.4f}")


def test_moutarde():
    print("\n[D] la moutarde")
    lus = {}
    for cls in (Mustard, Wheat):
        eng, (p,) = _monde([(0, 0)], [(0, cls, 3, 3)])
        eco = _eco(eng)
        eco.p.fill(0.2)
        lus[cls] = []
        for reseau in (0.0, 1.0):
            _poser(eco, "racines", reseau)
            lus[cls].append(nourriture_et_echange(p, eco, {}))
        check(f"{p.name} : gène vu par le réseau",
              gene_du_reseau(p) == (0.0 if cls is Mustard else p.gene("mycorhization")))
    check("elle n'en reçoit rien, le blé si", lus[Mustard][0] == lus[Mustard][1]
          and lus[Wheat][1][0][2][1] > lus[Wheat][0][0][2][1])


def test_bois():
    print("\n[E] le champignon du bois avance")
    def jardin(bois):
        eng, _ = _monde([(0, 0), (300, 0)])              # deux tuiles collées
        for i in (0, 1):
            eco = _eco(eng, i)
            eco.humidite.fill(1.2)
            eco.temperature_sol.fill(15.0)
            eco.mycelium.fill(0.0)
            eco.bois_semaine = [[bois] * eco.cols for _ in range(eco.rows)]
        _eco(eng, 0).mycelium.set(3, 5, 0.8)             # contre la tuile voisine
        R.avancer(sous_sol_du_monde(eng.game_state), {}, {})
        return _eco(eng, 0).mycelium.data, _eco(eng, 1).mycelium.data
    a, b = jardin(1.0)
    check("la parcelle d'à côté est gagnée, dans sa tuile et dans la voisine",
          a[3][4] == b[3][0] > 0.0 and a[2][5] == a[3][4], f"{b[3][0]:.4f} en une semaine")
    check("de proche en proche seulement", a[3][3] == b[3][1] == b[2][0] == 0.0)
    check("celle d'où il vient ne perd rien", a[3][5] == 0.8)
    a, b = jardin(0.0)
    check("sans bois mort, il n'avance pas", a[3][4] == b[3][0] == 0.0)


# --- F. EX-28, EX-29 -------------------------------------------------------------------
# Phosphore de cette terre, en part de l'équilibre, tenu chaque semaine : assez pour un plantain
# que le réseau aide, pas assez pour un plantain seul. À 0,35, les deux carrés restent
# pourpres jusqu'au bout ; à 1, aucun des deux [graine 42].
PAUVRE = 0.5
PLACES = [(r, c) for r in (1, 3, 5) for c in (1, 3, 5)]


def _deux_carres(graine):
    """Deux carrés de la même terre, blé et moutarde, loin de tout le reste."""
    tiles, ecos = [], {}
    for i, nom in enumerate(("BLE", "MOUTARDE")):
        tiles.append(Tile(tile_id=nom, soil_type="terre", grid_rows=7, grid_cols=7,
                          origin_x_cm=2000.0 * i))
        ecos[nom] = init_eco(nom, 7, 7, humidite=1.2, microbiome=0.3, soil_type="terre")
    return Engine({"tiles": tiles, "eco": ecos, "scores": {}, "current_player": "j", "week": 1,
                   "log": [], "seed": graine, "feral_off": True})


def _tenir_pauvre(eco):
    _, p, _ = equilibre_roche("terre")
    eco.p.fill(PAUVRE * p)
    for etage, part in zip(eco.mineraux, (0.6, 0.4)):
        etage[1][:] = [[PAUVRE * part * p] * eco.cols for _ in range(eco.rows)]


def _semer(tile, cls):
    occupees = {p.position for p in tile.plants if p.is_alive}
    for place in PLACES:
        if place not in occupees:
            tile.add_plant(cls, *place)


def _rotation(graine):
    """{carré: (réseau au premier printemps, sucres gagnés semaines 4 à 26, pourpre)}."""
    eng = _deux_carres(graine)
    lus = {t.tile_id: [0.0, 0.0, 0.0] for t in eng.tiles}
    for semaine in range(1, 79):
        an2, w = semaine > 52, (semaine - 1) % 52 + 1
        for tile in eng.tiles:
            _tenir_pauvre(eng._eco(tile))
            if semaine in (1, 53):
                tile.plants.clear()
            if w < 14:
                _semer(tile, PlantainLanceole if an2 else
                       {"BLE": Wheat, "MOUTARDE": Mustard}[tile.tile_id])
        eng.tick_semaine()
        for tile in eng.tiles:
            eco, lu = eng._eco(tile), lus[tile.tile_id]
            if semaine == 56:
                lu[0] = sum(map(sum, eco.reseaux["racines"])) / 49
            if an2 and 4 <= w <= 26:
                vivants = [p for p in tile.plants if p.is_alive]
                lu[1] += sum(p.bilan_net for p in vivants)
                lu[2] += sum(pourpre(p, eco, None) > 0.0 for p in vivants) / 23
    return lus


def test_rotation():
    print("\n[F] moutarde ou blé, puis plantain (EX-28, EX-29)")
    for graine in GRAINES:
        lus = _rotation(graine)
        (r_ble, net_ble, p_ble), (r_mou, net_mou, p_mou) = lus["BLE"], lus["MOUTARDE"]
        check(f"graine {graine} : réseau au plus à la moitié après la moutarde",
              r_mou <= r_ble / 2, f"{r_mou:.2f} contre {r_ble:.2f}")
        # Dit, non vérifié (DEC-55) : dans cette terre tenue pauvre, les 10 % venaient des chenilles
        # que la moutarde attire. EX-29 se juge au banc `moutarde_ble`. Pour mémoire :
        # check("… le plantain y gagne au moins 10 % de sucres en moins",
        #       net_mou <= 0.9 * net_ble, f"{100 * (net_mou / net_ble - 1):+.0f} %")
        print(f"  (dit, non vérifié) sucres {100 * (net_mou / net_ble - 1):+.0f} %")
        check("… et y est plus souvent pourpre", p_mou > p_ble,
              f"{p_mou:.1f} contre {p_ble:.1f} pieds sur 9")


# --- G. EX-45 --------------------------------------------------------------------------
def _pommiers(graine):
    """Réserves après 26 semaines : {(affaibli, parasite)}. Quatre pommiers seuls, chacun
    dans sa tuile, trop loin pour se gêner ou se passer le parasite."""
    places = [(affaibli, parasite) for affaibli in (False, True) for parasite in (False, True)]
    tiles, ecos = [], {}
    for i, _ in enumerate(places):
        tiles.append(Tile(tile_id=f"T{i}", soil_type="terre", grid_rows=8, grid_cols=8,
                          origin_x_cm=3000.0 * i))
        ecos[f"T{i}"] = init_eco(f"T{i}", 8, 8, humidite=1.2, microbiome=0.3, soil_type="terre")
    eng = Engine({"tiles": tiles, "eco": ecos, "scores": {}, "current_player": "j", "week": 14,
                  "log": [], "seed": graine, "feral_off": True})
    arbres = []
    for i, (affaibli, parasite) in enumerate(places):
        arbre = _pommier(eng, i, 4, 4)
        if affaibli:
            arbre.reserves *= 0.1
        _poser(ecos[f"T{i}"], "parasite", 0.6 if parasite else 0.0)
        arbres.append(arbre)
    mordu = 0
    for _ in range(26):
        eng.tick_semaine()
        mordu += sum(pression_parasite(a, eng._eco(t)) > 0.0
                     for a, t, (affaibli, _) in zip(arbres, eng.tiles, places) if not affaibli)
    return {cle: a.reserves for cle, a in zip(places, arbres)}, mordu


def test_parasite():
    print("\n[G] le parasite et le pommier (EX-45)")
    for graine in GRAINES:
        reserves, mordu = _pommiers(graine)
        sans, avec = reserves[True, False], reserves[True, True]
        check(f"graine {graine}, affaibli : au moins 5 % de réserves en moins",
              avec <= 0.95 * sans, f"{sans:.3f} → {avec:.3f}")
        check("… sain : aucun écart, jamais mordu", mordu == 0
              and abs(reserves[False, True] - reserves[False, False]) < 0.001)


def main() -> int:
    print("=== test_echange ===")
    for test in (test_paie, test_compte, test_retour, test_livraison, test_moutarde, test_bois,
                 test_rotation, test_parasite):
        test()
    rates = [n for n, ok in base._results if not ok]
    print(f"\n=== test_echange : {len(base._results) - len(rates)}/{len(base._results)} OK ===")
    return 1 if rates else 0


if __name__ == "__main__":
    sys.exit(main())
