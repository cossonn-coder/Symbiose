"""
SYMBIOSE — tests/test_reseaux.py
Les RÉSEAUX de champignons (réseaux fongiques ①) : comment ils avancent, d'une semaine à
l'autre et d'une parcelle à l'autre. Conception : `docs/champs/sol/
conception_reseaux_fongiques.md`, points 1 à 3 et 6.

  A. Bord     : une moitié vidée se regagne depuis l'autre, rang par rang, en des mois.
  B. Vivre    : ni avancée au sec ou au froid, ni départ sans nourriture ; le déclin.
  C. Plantes  : le blé verse des sucres, la moutarde non ; un arbre sain n'offre rien.
  D. Maison   : rien dessous, rien qui la traverse.
  E. Allée    : le réseau y passe là où des racines l'ont devancé, pas ailleurs.
  F. Forêt    : elle garde le parasite, sans créer de cellule ; sans elle il peut finir.
  G. Souches  : le champignon du bois en prend sa part, pas celle de l'hôte vivant.
  H. Ordre    : ni celui des tuiles, ni celui des cellules ne décide rien.
  I. Isolées  : deux tuiles superposées ne se parlent pas ; un pot n'a pas de réseau.
  J. État     : il passe au JSON et survit à un index refait.

Lancement (depuis data/code/) :  python3 -m tests.test_reseaux
"""
import json
import sys

import tests.test_sous_sol as base
from fields.peripherie import NORD, generer_ceinture
from fields.sous_sol import sous_sol_du_monde
from fields.sous_sol import reseaux as R
from fields.sous_sol.fiches_reseaux import FICHES
from plants import AppleTree, Bean, Clover, Comfrey, Mustard, Sunflower, Tomato, Wheat
from sim.bilan import sucres_sous_terre
from sim.engine.racines import est_hote, faiblesse
from sim.engine.reseaux import sucres_verses
from tools.simserver.racines_pont import bloc_sous_sol
from world import House
from world.container import make_container, planter_dans
from tests.test_sous_sol import _monde, _pommier, check


def _eco(eng, i=0):
    return eng._eco(eng.tiles[i])


def _poser(eco, nom, valeur, colonnes=None):
    for ligne in eco.reseaux[nom]:
        for c in range(eco.cols) if colonnes is None else colonnes:
            ligne[c] = valeur


def _rang(eco, nom, c) -> float:
    return sum(ligne[c] for ligne in eco.reseaux[nom]) / eco.rows


def _plein(grille) -> float:
    return max(max(ligne) for ligne in grille)


def _semaine(eng, sucres=1.0, hotes=None, eau=1.2, t_sol=15.0):
    """Une avancée seule, sans plante : mêmes eau, chaleur et sucres partout."""
    for tile in eng.tiles:
        eco = eng._eco(tile)
        eco.humidite.fill(eau)
        eco.temperature_sol.fill(t_sol)
        eco.bois_semaine = [[eco.bois_fresh_at(r, c) for c in range(eco.cols)]
                            for r in range(eco.rows)]
    sol = sous_sol_du_monde(eng.game_state)
    verses = {i: [sucres] for i in range(len(sol.monde))} if sucres else {}
    R.avancer(sol, verses, hotes or {})


def test_bord():
    print("\n[A] bord")
    eng, _ = _monde([(0, 0)], dim=10)
    eco = _eco(eng)
    _poser(eco, "racines", 0.7)
    _poser(eco, "racines", 0.0, range(5))
    retour, pleine = {}, 0
    for semaine in range(1, 53):
        _semaine(eng)
        if semaine == 1:
            check("pas d'un coup : presque rien la première semaine",
                  0.0 < _rang(eco, "racines", 4) < 0.1, f"{_rang(eco, 'racines', 4):.3f}")
        intact = _rang(eco, "racines", 7)
        for d in range(1, 6):
            if _rang(eco, "racines", 5 - d) >= intact / 2:
                retour.setdefault(d, semaine)
        if not pleine and _rang(eco, "racines", 4) > 0.95:
            pleine = semaine
        if semaine == 8:
            profil = [_rang(eco, "racines", 5 - d) for d in range(1, 6)]
    check("depuis le bord : chaque rang est plus pauvre que celui d'avant",
          all(a > b for a, b in zip(profil, profil[1:])), " ".join(f"{x:.3f}" for x in profil))
    rangs = [retour.get(d, 99) for d in range(1, 6)]
    check("les rangs reviennent l'un après l'autre", all(
        a < b for a, b in zip(rangs, rangs[1:])), f"à moitié en {rangs} semaines, tout étant au mieux")
    check("la première parcelle est pleine en 4 à 7 mois (DEC-23)", 17 <= pleine <= 30,
          f"{pleine} semaines")


def test_vivre():
    print("\n[B] vivre")
    def apres(n=10, depart=0.3, **conditions):
        eng, _ = _monde([(0, 0)])
        _poser(_eco(eng), "racines", depart)
        for _ in range(n):
            _semaine(eng, **conditions)
        return _rang(_eco(eng), "racines", 3)
    check("nourri, au frais et au doux : il monte", apres() > 0.6, f"{apres():.2f}")
    check("à sec, il n'avance pas", apres(eau=0.0) == 0.3)
    check("au froid non plus", apres(t_sol=1.0) == 0.3)
    doux, froid = apres(sucres=0.0), apres(sucres=0.0, t_sol=1.0)
    check("sans nourriture il décline, moins vite au froid", doux < froid < 0.3,
          f"{doux:.3f} et {froid:.3f} après dix semaines")
    check("rien à manger, rien au départ : rien ne naît", apres(depart=0.0, sucres=0.0) == 0.0)
    eng, _ = _monde([(0, 0)])
    _poser(_eco(eng), "racines", 0.0)
    semaines = 0
    while _rang(_eco(eng), "racines", 3) < 0.5:
        _semaine(eng)
        semaines += 1
    check("les spores seules refont un réseau, trois fois moins vite qu'un bord (10 semaines)",
          27 <= semaines < 99, f"à moitié en {semaines} semaines sans hiver")


def test_plantes():
    print("\n[C] plantes")
    eng, plantes = _monde([(0, 0), (900, 0)], [(0, Wheat, 3, 3), (1, Mustard, 3, 3)])
    for p in plantes:
        p.echange = 0.3, 0.3                            # terre pauvre, réseau d'ouverture
        p.sucres_reseau = sucres_sous_terre(p, 3.0)[1:]
    ble, moutarde = map(sucres_verses, plantes)
    check("le blé verse des sucres au réseau, la moutarde aucun", ble > 0.0 == moutarde,
          f"{ble:.3f}")
    _semaine(eng, sucres=0.0)                           # pose l'eau et la chaleur
    eng._avancer_reseaux()
    a, b = (_eco(eng, i).reseaux["racines"][3][3] for i in (0, 1))
    check("sous le blé le réseau tient mieux que sous la moutarde", a > b, f"{a:.3f} et {b:.3f}")
    eng, _ = _monde([(0, 0)])
    arbre = _pommier(eng, 0, 3, 3)
    offerts = []
    for reserves in (1.0, 0.1):
        arbre.reserves = reserves
        _semaine(eng)
        _poser(_eco(eng), R.HOTES, 0.0)
        eng._avancer_reseaux()
        offerts.append((faiblesse(arbre), _eco(eng).reseaux[R.HOTES][3][3]))
    check("un arbre sain n'offre rien au parasite, un arbre affaibli si",
          est_hote(arbre) and offerts[0] == (0.0, 0.0) and min(offerts[1]) > 0.0, f"{offerts}")
    eng.tiles[0].plants.remove(arbre)
    avant = _eco(eng).reseaux[R.HOTES][3][3]
    eng._avancer_reseaux()
    apres = _eco(eng).reseaux[R.HOTES][3][3]
    check("disparu, il reste mangeable un temps", abs(apres - 0.93 * avant) < 1e-12)
    _semaine(eng, hotes={0: [0.9, 0.9]})
    check("la mémoire ne dépasse pas 1", _eco(eng).reseaux[R.HOTES][0][0] == 1.0)


def test_maison():
    print("\n[D] maison")
    maison = House(center_x_cm=150.0, center_y_cm=150.0, width_cm=100.0, depth_cm=300.0)
    eng, _ = _monde([(0, 0)], maison=maison)            # colonnes 2 et 3 couvertes
    eco = _eco(eng)
    _poser(eco, "racines", 0.0, range(2, 6))
    for _ in range(20):
        _semaine(eng)
    check("rien dessous", all(ligne[2] == ligne[3] == 0.0 for g in eco.reseaux.values()
                              for ligne in g))
    # À droite du mur, le même retour que les spores seules : rien n'a traversé.
    seul, _ = _monde([(0, 0)])
    _poser(_eco(seul), "racines", 0.0)
    for _ in range(20):
        _semaine(seul)
    check("rien ne la traverse : au-delà, les spores seules",
          _rang(eco, "racines", 5) == _rang(_eco(seul), "racines", 5)
          and _rang(eco, "racines", 0) > 0.7, f"{_rang(eco, 'racines', 5):.3f}")


def test_allee():
    print("\n[E] allée")
    au_bord = {}
    for racines in (False, True):
        eng, _ = _monde([(0, 0), (350, 0)])             # une allée de 50 cm, colonne 6
        _poser(_eco(eng, 0), "racines", 0.7)
        _poser(_eco(eng, 1), "racines", 0.0)
        sol = sous_sol_du_monde(eng.game_state)
        if racines:                                     # une racine y est allée
            for ligne in range(6):
                sol.cellule(ligne, 6)
        for _ in range(20):
            _semaine(eng)
        au_bord[racines] = _rang(_eco(eng, 1), "racines", 0)
        if racines:
            sous = [h["reseaux"]["racines"] for h in sol.hors]
    check("l'allée où vont des racines porte le réseau", min(sous) > 0.3, f"{min(sous):.2f}")
    check("il gagne alors la tuile d'en face ; sans racines, l'allée l'arrête",
          au_bord[True] > 3 * au_bord[False], f"{au_bord[True]:.3f} contre {au_bord[False]:.3f}")
    eng, _ = _monde([(0, 0), (350, 0)])
    sol = sous_sol_du_monde(eng.game_state)
    sol.cellule(3, 6)
    _semaine(eng)
    for i, t in enumerate((2.0, 12.0)):
        _eco(eng, i).temperature_sol.fill(t)
    _, chaleur, *_ = R._relever(sol)
    check("sa chaleur est la moyenne des tuiles", chaleur[-1] == 0.5, f"{chaleur[-1]}")


def test_foret():
    print("\n[F] forêt")
    foret = [{"cote": NORD, "type": "foret"}]
    bord = {}
    for nom, ceinture in (("forêt", foret), ("prairie", None)):
        eng, _ = _monde([(0, 0)], ceinture=ceinture)
        eco, sol = _eco(eng), sous_sol_du_monde(eng.game_state)
        _poser(eco, "parasite", 0.02)
        for _ in range(520):                            # dix ans sans rien à manger
            _semaine(eng)
        perdu = _plein(eco.reseaux["parasite"])
        semaines = 0
        while _plein(eco.reseaux["parasite"]) < 0.3:    # un arbre faiblit le long du bord
            _semaine(eng, hotes={c: [0.5] for c in range(6)})
            semaines += 1
        bord[nom] = perdu, semaines
        check(f"{nom} : aucune cellule créée", not sol.hors and not bloc_sous_sol(eng.game_state))
    check("sans rien à manger, le jardin perd le parasite", bord["prairie"][0] == 0.0)
    check("un arbre faiblit au bord : la forêt l'apporte au moins deux fois plus tôt",
          2 * bord["forêt"][1] <= bord["prairie"][1],
          f"{bord['forêt'][1]} semaines contre {bord['prairie'][1]}, tout étant au mieux")
    # Une racine qui va en forêt y trouve le parasite ; une ceinture posée après le moteur compte.
    eng, _ = _monde([(0, 0)])
    sol = sous_sol_du_monde(eng.game_state)
    dedans, coin = sol.cellule(-1, 2), sol.cellule(-1, -1)
    _semaine(eng)
    avant = sol.hors[dedans - len(sol.lieux)]["reseaux"]["parasite"]
    eng.game_state["ceinture"] = foret
    _semaine(eng)
    lu = [sol.hors[n - len(sol.lieux)]["reseaux"]["parasite"] for n in (dedans, coin)]
    check("ceinture posée après le moteur : la lisière est prise dès la semaine d'après",
          (avant, *lu) == (0.0, 0.3, 0.0), f"{avant}, {lu}")


def test_souches():
    print("\n[G] souches")
    eng, _ = _monde([(0, 0)])
    eco = _eco(eng)
    for nom in ("parasite", "racines"):
        _poser(eco, nom, 0.1)
    for r in range(6):
        for c in (0, 5):
            eco.deposer_litiere(r, c, "bois", 2.0)
        eco.mycelium.set(r, 0, 0.8)                     # colonne 0 : déjà prise par le bois
    for _ in range(52):
        _semaine(eng)
    prise, libre, nue = (_rang(eco, "parasite", c) for c in (0, 5, 2))
    check("le parasite vit de la souche libre, à peine de celle du champignon du bois",
          nue < prise < libre / 2, f"{libre:.3f} contre {prise:.3f}, terre nue {nue:.3f}")
    racines = [eco.reseaux["racines"][3][c] for c in (0, 2)]
    check("le réseau des racines, lui, vit à côté", racines[0] == racines[1])
    mange = R._nourriture(FICHES["parasite"], {"hotes": [1.0, 0.0], "bois": [0.0, 1.0]}, {"bois": [1.0, 1.0]})
    check("il ne se dispute que le bois mort, pas l'hôte vivant (DEC-22)",
          mange[0] == 1.0 and abs(mange[1] - 0.4 * 0.3) < 1e-12, f"{mange}")


def _tous(eng):
    """Tous les réseaux du jardin : par tuile, puis hors tuile, par place."""
    return ({t.tile_id: eng._eco(t).reseaux for t in eng.tiles},
            sorted((h["ligne"], h["colonne"], sorted(h["reseaux"].items()))
                   for h in eng.game_state["sous_sol"]["hors"]))


def test_ordre():
    print("\n[H] ordre")
    plantes = [(0, Bean, 3, 5), (0, Clover, 1, 5), (0, Mustard, 4, 5), (1, Sunflower, 3, 0),
               (1, Comfrey, 5, 0), (1, Wheat, 1, 0), (2, Tomato, 0, 3), (2, Bean, 0, 1)]
    def monde(ceinture=None):
        eng, _ = _monde([(0, 0), (300, 0), (0, 350)], plantes, ceinture=ceinture,
                        sols=("terre", "argile", "sable"))
        _pommier(eng, 0, 1, 1).reserves = 0.1
        return eng
    droit, envers = monde(), monde()
    envers.game_state["tiles"].reverse()
    for _ in range(40):
        droit.tick_semaine()
        envers.tick_semaine()
    # La forêt n'arrive qu'ensuite, pour les réseaux seuls : avec une ceinture, la faune
    # dépend, elle, de l'ordre des tuiles (défaut d'avant ce sprint).
    for eng in (droit, envers):
        eng.game_state["ceinture"] = generer_ceinture(7)
        for _ in range(10):
            eng._avancer_reseaux()
    check("tuiles à l'envers : mêmes réseaux, au bit près", _tous(droit) == _tous(envers))
    a, b = monde(generer_ceinture(7)), monde(generer_ceinture(7))
    for _ in range(40):
        a.tick_semaine()
    places = [(h["ligne"], h["colonne"]) for h in a.game_state["sous_sol"]["hors"]]
    for q in reversed(places):
        sous_sol_du_monde(b.game_state).cellule(*q)
    for _ in range(40):
        b.tick_semaine()
    check("cellules hors tuile nées dans l'autre sens : pareil", _tous(a) == _tous(b),
          f"{len(places)} cellules")
    for nom, eng in (("première", droit), ("seconde", a)):
        prises = [dict(x) for *_, x in _tous(eng)[1]]
        check(f"… et la {nom} mesure avait de quoi se tromper",
              any(x["racines"] > 0.1 for x in prises)
              and any(x["parasite"] == 0.3 for x in prises))


def test_isolees():
    print("\n[I] isolées")
    eng, _ = _monde([(0, 0), (0, 0)])
    _poser(_eco(eng, 0), "racines", 0.7)
    _poser(_eco(eng, 1), "racines", 0.0)
    seul, _ = _monde([(0, 0)])
    _poser(_eco(seul), "racines", 0.0)
    for _ in range(15):
        _semaine(eng)
        _semaine(seul)
    check("deux tuiles superposées ne se parlent pas",
          _eco(eng, 1).reseaux["racines"] == _eco(seul).reseaux["racines"]
          and _rang(_eco(eng, 0), "racines", 3) > 0.7)
    eng, _ = _monde([(0, 0), (20, 400)])                # la seconde est mal calée sur la grille
    _poser(_eco(eng, 1), "racines", 0.0, range(3))
    for _ in range(15):
        _semaine(eng)
    check("une tuile isolée se regagne depuis ses propres parcelles",
          _rang(_eco(eng, 1), "racines", 2) > 3 * _rang(_eco(eng, 1), "racines", 0))
    pot = make_container("pot", "terreau", 20.0, 50.0, 50.0)
    planter_dans(pot, Tomato)
    avant = json.dumps(pot.eco.reseaux)
    eng, _ = _monde([(0, 0)])
    eng.game_state["containers"] = [pot]
    for _ in range(6):
        eng.tick_semaine()
    check("un pot n'a pas de réseau : rien n'y bouge", json.dumps(pot.eco.reseaux) == avant)


def test_etat():
    print("\n[J] état")
    eng, _ = _monde([(0, 0)])
    _pommier(eng, 0, 3, 3)
    for _ in range(4):
        eng.tick_semaine()
    etat = eng.game_state["sous_sol"]
    copie = json.loads(json.dumps(etat))
    check("les réseaux passent au JSON", copie == etat and etat["hors"]
          and json.loads(json.dumps(_eco(eng).reseaux)) == _eco(eng).reseaux)
    eng.game_state["sous_sol"] = json.loads(json.dumps(etat))
    sous_sol_du_monde(eng.game_state)
    check("index refait : mêmes réseaux hors tuile", eng.game_state["sous_sol"] == copie)
    un, deux = (R.ouvrir(6, 6, f"T0/{graine}")["parasite"] for graine in (42, 7))
    check("les foyers du parasite changent avec la graine du monde", un != deux
          and all(sum(x > 0.0 for ligne in g for x in ligne) <= 1 for g in (un, deux)))


def main() -> int:
    print("=== test_reseaux ===")
    for test in (test_bord, test_vivre, test_plantes, test_maison, test_allee, test_foret,
                 test_souches, test_ordre, test_isolees, test_etat):
        test()
    rates = [n for n, ok in base._results if not ok]
    print(f"\n=== test_reseaux : {len(base._results) - len(rates)}/{len(base._results)} OK ===")
    return 1 if rates else 0


if __name__ == "__main__":
    sys.exit(main())
