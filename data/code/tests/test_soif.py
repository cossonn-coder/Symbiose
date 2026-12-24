"""
SYMBIOSE — tests/test_soif.py
BOIRE À TROIS ÉTAGES, ET AVOIR SOIF (sprint trois profondeurs ③).
Conception : `docs/champs/sol/conception_trois_profondeurs.md`, points 8 à 10.

  1. TABLE    — chaque espèce du catalogue dit où sont ses racines (trois parts, somme 1) ;
  2. OFFRE    — pleine jusqu'à la demi-réserve ; rien d'une terre gorgée, sauf pour qui la
                tolère ; aucune racine dans la roche ni dessous ;
  3. SERVICE  — bu = retiré de la terre, en mm, étage par étage ; au prorata s'il en
                manque ; ni l'ordre des plantes ni celui des tuiles ne décide rien ;
  4. AIR      — deux couronnes au coude à coude se partagent l'air ; un caduc nu ne boit pas ;
  5. LECTEURS — `eau_percue` et le port flétri lisent l'eau reçue ; un pot, et une plante
                pas encore servie, gardent l'ancienne lecture ; des vaisseaux rompus ne
                font flétrir que s'ils freinent les feuilles ;
  6. SOIF     — le haut sec, l'herbe à racines courtes a soif, l'arbre non ; elle se
                redresse à la première pluie, même si quelques vaisseaux ont cédé.

Lancement (depuis data/code/) :  python3 -m tests.test_soif
"""
import sys
from math import fsum

import tests.test_sous_sol as base
from fields.sous_sol import lire_eau, servir_eau, sous_sol_du_monde
from fields.sous_sol import eau as E
from plants import (PERENNIAL_CATALOGUE, PLANT_CATALOGUE, AppleTree, Clover, OakTree,
                    Sunflower, Tomato, Yarrow)
from plants.catalogue import WEED_CATALOGUE
from plants.perennials.rives import Alder
from sim.actions.conteneurs import repiquer
from sim.bilan import f_eau
from sim.embolie import maj_embolie
from sim.engine.boire import boire, racines_possibles
from sim.engine.racines import HUM_SERVIE, eau_percue
from sim.semiologie import secheresse
from tests.test_sous_sol import PLANTES, _monde, _pommier, check
from world.container import make_container, planter_dans

ETE, HIVER = 14, 42                      # semaines de l'année


def _boire(eng, semaine=ETE, saison="ete", ordre=1):
    """Un service d'eau seul, sur le sol tel qu'il est."""
    sol = sous_sol_du_monde(eng.game_state)
    return boire(sol, [(eng._eco(t), [p for p in t.plants if p.is_alive][::ordre])
                       for t in eng.tiles[::ordre]], saison, semaine)


def _remplir(eco, haut, milieu, fond):
    """Met chaque étage à cette part de sa réserve."""
    k1, k2 = E.etages_dessous(eco.profil)[:2]
    for r in range(eco.rows):
        for c in range(eco.cols):
            bornes = E.bornes_haut(eco, r, c)
            eco.humidite.data[r][c] = E.en_h(haut * bornes[1], *bornes)
            eco.mm_milieu[r][c], eco.mm_fond[r][c] = milieu * k1, fond * k2


def _mm(eng):
    """Toute l'eau du monde, par étage : tuiles, puis terre hors tuile."""
    sol, haut, milieu, fond = sous_sol_du_monde(eng.game_state), [], [], []
    for eco in eng.game_state["eco"].values():
        for r in range(eco.rows):
            for c in range(eco.cols):
                haut.append(E.en_mm(eco.humidite.data[r][c], *E.bornes_haut(eco, r, c)))
                milieu.append(eco.mm_milieu[r][c])
                fond.append(eco.mm_fond[r][c])
    for h in sorted(sol.hors, key=lambda h: (h["ligne"], h["colonne"])):
        haut.append(E.en_mm(h["eau"], 1.9, 28.0, 16.8))
        milieu.append(h["mm_milieu"])
        fond.append(h["mm_fond"])
    return haut, milieu, fond


def test_table():
    print("\n[1] table des racines")
    especes = {cls for cat in (PLANT_CATALOGUE, WEED_CATALOGUE, PERENNIAL_CATALOGUE)
               for cls in cat.values()}
    muettes = sorted(c.__name__ for c in especes if "racines_etages" not in vars(c))
    check("chaque espèce du catalogue a ses trois parts", not muettes,
          f"{len(especes)} espèces" + (f", sans : {muettes}" if muettes else ""))
    fausses = [c.__name__ for c in especes if len(c.racines_etages) != 3
               or min(c.racines_etages) < 0.0 or abs(sum(c.racines_etages) - 1.0) > 1e-9]
    check("parts positives, somme 1", not fausses, " ".join(fausses))


def test_offre():
    print("\n[2] offre")
    eng, _ = _monde([(0, 0)])
    eco = eng.game_state["eco"]["T0"]
    sol = sous_sol_du_monde(eng.game_state)
    n = eco.sous_sol.parcelle(2, 2)
    _remplir(eco, 0.5, 0.25, 0.0)
    offre = lire_eau(sol, n)[0]
    check("pleine à la demi-réserve, puis en proportion",
          all(abs(a - b) < 1e-9 for a, b in zip(offre, (1.0, 0.5, 0.0))), f"{offre}")
    _remplir(eco, 1.0, 1.5, 1.5)                       # gros pores presque pleins dessous
    ordinaire, tolerant = lire_eau(sol, n)[:2]
    check("terre gorgée dessous : rien pour une plante ordinaire",
          ordinaire == (1.0, 0.0, 0.0) and tolerant == (1.0, 1.0, 1.0))
    profil = eco.profil
    for faux, etages in ((("terre", "roche", "roche"), 1), (("terre", "terre", "roche"), 2),
                         (("terre", "roche", "terre"), 1)):
        eco.profil = faux
        check(f"{'/'.join(faux)} : des racines dans {etages} étage(s)",
              lire_eau(sol, n)[2] == etages)
    eco.profil = profil
    parts = racines_possibles(AppleTree.racines_etages)
    check("ce qui ne descend pas s'étale au-dessus : la somme reste 1",
          all(abs(sum(p) - 1.0) < 1e-12 for p in parts[1:])
          and parts[2][2] == 0.0 and parts[1] == (1.0, 0.0, 0.0))

    recues = {}
    for espece in (AppleTree, Alder):                   # l'aulne vit les pieds dans l'eau
        eng, (p,) = _monde([(0, 0)], [(0, espece, 2, 2)])
        p.genes["tolerance_asphyxie"] = 1.0
        _remplir(eng.game_state["eco"]["T0"], 0.0, 1.5, 1.5)
        _boire(eng)
        recues[espece] = p.eau_recue
    check("pieds dans l'eau, haut sec : l'aulne boit, le pommier non",
          recues[Alder] == 1.0 and recues[AppleTree] < 0.6,
          f"{recues[Alder]:.2f} et {recues[AppleTree]:.2f}")


def test_service():
    print("\n[3] service")
    mondes = []
    for ordre in (1, -1):
        eng, _ = _monde([(0, 0), (350, 0)], PLANTES)
        _pommier(eng, 0, 4, 4)
        for eco in eng.game_state["eco"].values():
            _remplir(eco, 0.03, 0.01, 0.002)            # il en manquera
        _boire(eng, ordre=ordre)                        # crée les cellules hors tuile
        avant = _mm(eng)
        bus = _boire(eng, ordre=ordre)
        apres = _mm(eng)
        mondes.append((apres, {(p.name, t.tile_id, p.position): (p.eau_recue, bus.get(id(p)))
                               for t in eng.tiles for p in t.plants}))
    check("plantes et tuiles à l'envers : même service, au bit près", mondes[0] == mondes[1])
    perdus = [fsum(a) - fsum(b) for a, b in zip(avant, apres)]
    check("bu = retiré de la terre, aux trois étages",
          abs(fsum(bus.values()) - fsum(perdus)) < 1e-9 and min(perdus) > 0.0,
          " / ".join(f"{x:.3f}" for x in perdus) + " mm")
    check("aucun étage sous zéro", all(v >= 0.0 for etage in apres for v in etage))

    # Deux semis de la même espèce sur UNE parcelle, haut presque vide : au prorata.
    eng, (a, b) = _monde([(0, 0)], [(0, Tomato, 2, 2), (0, Tomato, 2, 2)])
    a.current_stage = b.current_stage = 0
    b.feuillage = 0.5                                   # deux fois moins de feuilles
    eco = eng.game_state["eco"]["T0"]
    _remplir(eco, 0.6, 0.6, 0.6)
    bus = _boire(eng)
    plein = {id(p): bus[id(p)] for p in (a, b)}
    check("servies en entier : eau reçue pleine", a.eau_recue == b.eau_recue == 1.0,
          f"{plein[id(a)]:.3f} et {plein[id(b)]:.3f} mm")
    sol = sous_sol_du_monde(eng.game_state)
    n = eco.sous_sol.parcelle(2, 2)
    _remplir(eco, 0.1, 0.0, 0.0)
    terre = lire_eau(sol, n)
    present = terre[3][0]
    terre[-1].extend([(3.0 * present, 0.0, 0.0), (present, 0.0, 0.0)])
    parts = servir_eau(sol, {n: terre})
    check("s'il en manque, la même part à chacune, et l'étage est vide",
          abs(parts[n][0] - 0.25) < 1e-12 and parts[n][1:] == (1.0, 1.0)
          and lire_eau(sol, n)[3][0] == 0.0)


def test_air():
    print("\n[4] air")
    def verger(*colonnes):
        eng, _ = _monde([(0, 0)], dim=20)
        for c in colonnes:
            _pommier(eng, 0, 9, c)
        eco = eng.game_state["eco"]["T0"]
        _remplir(eco, 1.0, 1.0, 1.0)
        # Lumière pleine partout : ici, seul le partage de l'AIR est regardé.
        eco.lumiere.light_received = lambda p: 1.0
        return fsum(_boire(eng).values())

    # Chaque arbre a sa forme (gènes) : on compare aux MÊMES arbres, pris un à un.
    un, voisin, loin = verger(4), verger(5), verger(15)
    ensemble, serres = verger(4, 15), verger(4, 5)
    check("deux arbres écartés boivent autant que chacun seul",
          abs(ensemble - un - loin) < 1e-9, f"{ensemble:.0f} mm")
    check("serrés, ils se partagent l'air", max(un, voisin) < serres < 0.8 * (un + voisin),
          f"{serres:.0f} mm contre {un + voisin:.0f}")
    eng, (p,) = _monde([(0, 0)], [(0, OakTree, 2, 2)])
    _boire(eng, HIVER, "hiver")
    check("un caduc nu ne boit rien, et n'a pas soif", not _boire(eng, HIVER, "hiver")
          and p.eau_recue == 1.0)


def test_lecteurs():
    print("\n[5] lecteurs")
    eng, (p,) = _monde([(0, 0)], [(0, Tomato, 2, 2)])
    eco = eng.game_state["eco"]["T0"]
    check("pas encore servie : l'humidité du pied, et la mémoire de soif",
          p.eau_recue is None and eau_percue(p, eco, 1.3) == 1.3)
    p.drought_memory = 0.8
    ancienne = secheresse(p, eco, "ete")
    p.eau_recue = 1.0
    check("servie : l'eau reçue seule compte", ancienne > 0.0
          and secheresse(p, eco, "ete") == 0.0 and eau_percue(p, eco, 0.0) == HUM_SERVIE)
    p.eau_recue = 0.3
    check("30 % d'eau reçue : port au plus bas", abs(secheresse(p, eco, "ete") - 1.0) < 1e-9)
    p.eau_recue, p.embolie = 1.0, 0.45
    check("près de la moitié des vaisseaux rompus : flétrie même après la pluie",
          secheresse(p, eco, "ete") > 0.0)
    p.embolie = 0.15
    check("quelques vaisseaux rompus, et de l'eau : plus rien ne se voit",
          secheresse(p, eco, "ete") == 0.0)
    # Le signe ne ment pas : flétrie si et seulement si l'eau freine la photosynthèse.
    p.genes["tolerance_secheresse"] = 1.0
    accord = True
    for recue in range(21):
        for rompus in range(19):
            p.eau_recue, p.embolie = recue / 20, rompus / 20
            frein = 1.0 - f_eau(p, eau_percue(p, eco, 1.0), 1.0)
            accord &= abs(secheresse(p, eco, "ete") - frein) < 1e-9
    check("tolérance ordinaire : flétrie autant que ses feuilles sont freinées", accord)
    # Racines perdues : moins d'eau reçue, comptées une seule fois.
    _remplir(eco, 0.2, 0.2, 0.2)
    p.embolie = 0.0
    _boire(eng)
    entiere = p.eau_recue
    _remplir(eco, 0.2, 0.2, 0.2)
    p.pourriture_memory = 0.5
    _boire(eng)
    check("moitié des racines pourries : moitié moins d'eau",
          abs(p.eau_recue - 0.5 * entiere) < 1e-6
          and eau_percue(p, eco, 1.0) == HUM_SERVIE * p.eau_recue,
          f"{entiere:.2f} → {p.eau_recue:.2f}")

    eng, _ = _monde([(0, 0)])
    ctn = make_container("pot", "terreau", 10.0, 125.0, 125.0)
    pot = planter_dans(ctn, Tomato)
    eng.game_state["containers"] = [ctn]
    for _ in range(3):
        eng.tick_semaine()
    check("en pot : jamais servie par le sous-sol", pot.is_alive and pot.eau_recue is None)
    cause = repiquer(eng.game_state, "j", ctn, eng.tiles[0], 4, 4)
    avant = pot.eau_recue
    eng.tick_semaine()
    check("repiquée en terre : servie dès la première semaine",
          cause and avant is None and pot.eau_recue is not None, f"{cause}, {pot.eau_recue}")


def test_soif():
    print("\n[6] soif")
    eng, (herbe, arbre) = _monde([(0, 0), (900, 0)], [(0, Yarrow, 2, 2), (1, OakTree, 2, 2)])
    for eco in eng.game_state["eco"].values():
        _remplir(eco, 0.05, 1.0, 1.0)
    _boire(eng)
    eco = eng.game_state["eco"]["T0"]
    check("haut sec : l'achillée a soif, le chêne non",
          secheresse(herbe, eco, "ete") > 0.5 and arbre.eau_recue >= 0.9,
          f"{herbe.eau_recue:.2f} et {arbre.eau_recue:.2f}")
    _remplir(eco, 0.6, 1.0, 1.0)
    _boire(eng)
    check("après une vraie pluie, elle se redresse", secheresse(herbe, eco, "ete") == 0.0)

    # Tout le jardin sec trop longtemps : des vaisseaux cèdent, puis l'averse.
    eng, (herbe,) = _monde([(0, 0)], [(0, Yarrow, 2, 2)])
    eco = eng.game_state["eco"]["T0"]
    for _ in range(12):
        if herbe.embolie >= 0.1:
            break
        _remplir(eco, 0.02, 0.02, 0.02)
        _boire(eng)
        maj_embolie(herbe, eau_percue(herbe, eco, 0.0), 1.0, None)
    au_sec = secheresse(herbe, eco, "ete")
    _remplir(eco, 1.0, 0.5, 0.5)
    _boire(eng)
    check("une sécheresse qui a rompu des vaisseaux : redressée aussi, ils restent rompus",
          au_sec == 1.0 and secheresse(herbe, eco, "ete") == 0.0 and herbe.embolie >= 0.1,
          f"{herbe.embolie:.2f} de vaisseaux rompus")


def main() -> int:
    print("=== test_soif ===")
    for test in (test_table, test_offre, test_service, test_air, test_lecteurs, test_soif):
        test()
    rates = [n for n, ok in base._results if not ok]
    total = len(base._results)
    print(f"\n=== test_soif : {total - len(rates)}/{total} OK ===")
    return 1 if rates else 0


if __name__ == "__main__":
    sys.exit(main())
