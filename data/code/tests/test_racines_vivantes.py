"""
SYMBIOSE — tests/test_racines_vivantes.py
Les RACINES VIVANTES et la PROFONDEUR qui se transmet (nourriture et racines ③, DEC-17 et
DEC-24, exigences EX-19 et EX-22). Conception :
`docs/champs/sol/conception_nourriture_racines.md`, points 7 et 8.

  A. Parts    : l'espèce, décalée par le gène ; la somme fait toujours 1, même sur la roche.
  B. Glisse   : 2 % par semaine au plus, bornée, vers l'étage qui donne.
  C. Tick     : après tout le reste ; ni l'ordre des plantes ni celui des tuiles ne compte.
  D. Quoi     : l'eau, et le minéral qui manque s'il en manque un.
  E. Prix     : des sucres, au bilan, que la terre ne reçoit pas.
  F. Pots     : un seul étage, rien ne glisse et rien ne se paie.
  G. EX-22    : un gros arrosage rare fait descendre les racines, un petit souvent non.
  H. EX-19    : la lignée profonde gagne sur le sable sec, la courte en terre arrosée.

Lancement (depuis data/code/) :  python3 -m tests.test_racines_vivantes
"""
import sys

import sim.engine.prelevement as PR
from bancs.base import build_banc_tile
from bancs.sous_sol import _installee
from fields.ecofields.constants import ALT_BASE
from fields.sous_sol import DOSE_MM, etages_de, glisser, ouvrir_haut, racines_possibles, verser
from fields.sous_sol.racines_vivantes import PAS, POIDS_MAX, POIDS_MIN
from plants import AppleTree, Clover, PlantInstance, Tomato
from plants.species import PlantainLanceole
from sim.bilan import COUT_PROFONDEUR, bilan, part_racinaire, production, semaine_bilan
from sim.engine import Engine
from sim.temps_impose import lire_option
from tests.test_sous_sol import PLANTES, _monde, _pommier
from world.container import make_container, planter_dans

GRAINES = (42, 7, 2026)
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail else ""))


def _plante(espece=Clover, h=None):
    plante = PlantInstance(plant_class=espece, position=(0, 0))
    plante.genes = {} if h is None else {"profondeur_racines": h}
    return plante


def _rond(x, n=3):
    return tuple(round(v, n) for v in x)


def test_parts():
    print("\n[A] les parts de racines")
    for espece in (Clover, AppleTree):
        check(f"{espece.name}, lignée ordinaire : les parts de l'espèce",
              etages_de(_plante(espece)) is racines_possibles(espece.racines_etages))
        courte, moyenne, profonde = (etages_de(_plante(espece, h)) for h in (0.7, 1.0, 1.3))
        check("… profonde : moins en haut, plus au fond ; courte : l'inverse",
              courte[3][0] > moyenne[3][0] > profonde[3][0]
              and courte[3][2] < moyenne[3][2] < profonde[3][2],
              [_rond(p[3]) for p in (courte, moyenne, profonde)])
        check("… la somme fait 1 à toute profondeur de terre",
              all(abs(sum(p) - 1.0) < 1e-12 for e in (courte, profonde) for p in e[1:]))
        check("… sur la roche dès 20 cm, toutes en haut",
              courte[1] == profonde[1] == (1.0, 0.0, 0.0))
    plante = _plante(h=1.2)
    parts = etages_de(plante)
    check("relue sans rien changer : le même calcul, pas un second", etages_de(plante) is parts)
    plante.genes["profondeur_racines"] = 1.4
    check("le gène change (greffe, mutation) : elle est refaite", etages_de(plante) != parts)


def test_glisse():
    print("\n[B] la glisse d'une semaine")
    plante = _plante()
    glisser(plante, (0.2, 1.0, 1.0))
    haut, milieu, fond = plante.racines_vivantes
    check("vers les étages qui donnent, 2 % au plus",
          1.0 - PAS <= haut < 1.0 < milieu == fond <= 1.0 + PAS, plante.racines_vivantes)
    for offres, quoi in (((0.7, 0.7, 0.7), "partout pareil"), ((0.0, 0.0, 0.0), "rien nulle part"),
                         ((0.4, None, None), "un seul étage")):
        temoin = _plante()
        glisser(temoin, offres)
        check(f"{quoi} : les parts ne bougent pas",
              etages_de(temoin) == etages_de(_plante()), temoin.racines_vivantes)
    roche = _plante()
    glisser(roche, (0.2, 1.0, None))
    check("un étage sans racine ne compte pas dans la moyenne et garde son poids",
          roche.racines_vivantes[2] == 1.0 and roche.racines_vivantes[1] > 1.0)
    for _ in range(300):
        glisser(plante, (0.0, 1.0, 1.0))
    check("bornée : une herbe ne devient pas un arbre",
          plante.racines_vivantes == (POIDS_MIN, POIDS_MAX, POIDS_MAX))
    for _ in range(300):
        glisser(plante, (1.0, 0.0, 0.0))
    check("et réversible", plante.racines_vivantes == (POIDS_MAX, POIDS_MIN, POIDS_MIN))


def test_tick():
    print("\n[C] dans la semaine")
    eng, (plante,) = _monde([(0, 0)], [(0, Clover, 3, 3)])
    eco = eng._eco(eng.tiles[0])
    for ligne in eco.humidite.data:                       # le haut sèche, le dessous est plein
        ligne[:] = [0.15] * len(ligne)
    lus, avant = [], etages_de(plante)
    vrais = {nom: getattr(PR, nom) for nom in ("boire", "nourriture_et_echange")}
    for nom, vrai in vrais.items():
        setattr(PR, nom, lambda *a, _v=vrai, **k: (lus.append(etages_de(plante)), _v(*a, **k))[1])
    try:
        eng.tick_semaine()
    finally:
        for nom, vrai in vrais.items():
            setattr(PR, nom, vrai)
    check("l'eau et la nourriture lisent la répartition d'avant la glisse",
          len(lus) == 2 and all(x is avant for x in lus))
    check("la semaine d'après lit la nouvelle, plus basse",
          etages_de(plante)[3][0] < avant[3][0], _rond(etages_de(plante)[3], 4))

    mondes = []
    for envers in (False, True):
        eng, _ = _monde([(0, 0), (350, 0)], PLANTES, sols=("terre", "sable"))
        _pommier(eng, 0, 5, 5)
        if envers:
            eng.game_state["tiles"].reverse()
            for t in eng.tiles:
                t.plants.reverse()
        eng._prelever([[] for _ in eng.tiles], "ete", 20)
        mondes.append(sorted((t.tile_id, p.position, p.name, p.racines_vivantes)
                             for t in eng.tiles for p in t.plants))
    check("plantes et tuiles à l'envers : mêmes racines, au bit près", mondes[0] == mondes[1])


def test_quoi():
    print("\n[D] vers quoi elles vont")
    bas = {}
    for nom, vide in (("terre riche partout", None), ("haut sans azote", "haut"),
                      ("dessous sans azote", "bas")):
        eng, (plante,) = _monde([(0, 0)], [(0, Tomato, 3, 3)])
        eco = eng._eco(eng.tiles[0])
        for grille in ([eco.n.data] if vide == "haut" else
                       [etage[0] for etage in eco.mineraux] if vide else []):
            for ligne in grille:
                ligne[:] = [0.0] * len(ligne)
        depart = 1.0 - etages_de(plante)[3][0]
        eng._prelever([[]], "ete", 20)
        bas[nom] = 1.0 - etages_de(plante)[3][0] - depart, plante.nutrition_sentie[1]
    check("rien ne manque et l'eau est partout pareille : elles ne bougent pas",
          abs(bas["terre riche partout"][0]) < 1e-12 and bas["terre riche partout"][1] is None,
          bas["terre riche partout"])
    check("l'azote manque en haut : elles descendent le chercher",
          bas["haut sans azote"][1] == "N" and bas["haut sans azote"][0] > 1e-3,
          bas["haut sans azote"])
    check("le dessous est vide, le haut nourrit encore : rien ne manque, rien ne bouge",
          bas["dessous sans azote"][1] is None and abs(bas["dessous sans azote"][0]) < 1e-12,
          bas["dessous sans azote"])


SEMAINE = dict(saison="ete", presence=1.0, light_eff=1.0, hum_percue=1.0, temp=20.0,
               t_feuille=22.0, t_air=18.0, f_nut=1.0, f_allelo=1.0)


def test_prix():
    print("\n[E] ce que coûte la profondeur")
    lus = {}
    for h in (0.7, 1.0, 1.3):
        plante = _plante(PlantainLanceole, h)
        plante.current_stage = 1
        semaine_bilan(plante, **SEMAINE)
        lus[h] = plante.bilan_net, plante.part_racinaire
    p = production(plante, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0)
    check("10 % de la production par unité, rendus en dessous de 1",
          all(abs(lus[1.0][0] - lus[h][0] - COUT_PROFONDEUR * (h - 1.0) * p) < 1e-9
              for h in lus), {h: round(n, 3) for h, (n, _) in lus.items()})
    check("ces sucres ne deviennent pas des exsudats : la terre n'en reçoit rien",
          len({x for _, x in lus.values()}) == 1 and lus[1.3][1] == part_racinaire(plante, p))
    args = (1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 18.0, False)
    check("`bilan` compte comme `semaine_bilan`",
          abs(bilan(_plante(PlantainLanceole, 1.0), *args)
              - bilan(_plante(PlantainLanceole, 1.3), *args) - 0.3 * COUT_PROFONDEUR * p) < 1e-9)
    check("la croissance ne le paie pas une seconde fois",
          _plante(PlantainLanceole, 1.6).cout_genetique() == 1.0)


def test_pots():
    print("\n[F] dans un pot")
    recus = []
    for h in (0.5, 1.5):
        pot = make_container("POT", "terreau", 20.0, 0.0, 0.0)
        plante = planter_dans(pot, Tomato)
        plante.genes = {"profondeur_racines": h}
        for semaine in range(14, 22):
            pot.tick("ete", 42, semaine)
        recus.append((plante.racines_vivantes, plante.growth_factor, plante.reserves,
                      plante.current_stage, pot.eco.n.data, pot.eco.humidite.data))
    check("lignée courte ou profonde, le même plant au même pot", recus[0] == recus[1])
    check("ses racines n'ont pas glissé", recus[0][0] is None)


PLANTAINS = [(r, c) for r in (1, 4, 6) for c in (1, 4, 7)]


def _banc(tuiles, graine, semaine, temps, altitude=0.5):
    """`tuiles` = [(nom, sol, valeurs d'ouverture, [(place, gène)])], plantains d'un an, sans
    herbes sauvages, terrain plat, haut plein. `altitude` en cm : 0,5 est le fond d'un creux,
    où l'averse se ramasse ; `ALT_BASE`, la mi-hauteur du jardin."""
    tiles, ecos = [], {}
    for i, (nom, sol, valeurs, plants) in enumerate(tuiles):
        tile, eco = build_banc_tile(nom, sol, 8, 10, 200.0 + i * 550.0, 1550.0,
                                    humidite=1.2, altitude=altitude, **valeurs)
        ouvrir_haut(eco)
        for place, h in plants:
            plante = _installee(tile, PlantainLanceole, place, 1.0)
            plante.current_stage, plante.genes = 1, {"profondeur_racines": h}
        tiles.append(tile)
        ecos[nom] = eco
    return Engine({"tiles": tiles, "eco": ecos, "scores": {}, "current_player": "j",
                   "week": semaine, "log": [], "seed": graine, "feral_off": True,
                   "temps_impose": lire_option({str(s): t for s, t in temps.items()})})


# La nourriture, l'acidité et la vie du sol du jardin à l'ouverture, terre par terre.
JARDIN = {"sable": {"n": 0.6, "p": 0.6, "k": 0.6, "ph": 5.7, "microbiome": 0.2},
          "terre": {"n": 1.0, "p": 1.0, "k": 1.0, "ph": 6.8, "microbiome": 0.3}}


def test_ex22():
    print("\n[G] même eau, un gros arrosage par mois ou un petit par semaine (EX-22)")
    plants = [(place, 1.0) for place in PLANTAINS]
    for graine in GRAINES:
        eng = _banc([(nom, "terre", JARDIN["terre"], plants) for nom in ("PETIT", "GROS")],
                    graine, 7, dict.fromkeys(range(7, 29), "sec"))
        for semaine in range(20):
            for place in PLANTAINS:
                verser(eng.game_state["eco"]["PETIT"], *place, DOSE_MM)
                if semaine % 4 == 0:
                    verser(eng.game_state["eco"]["GROS"], *place, 4 * DOSE_MM)
            eng.tick_semaine()
        petit, gros = (sum(1.0 - etages_de(p)[3][0] for p in t.plants) / len(PLANTAINS)
                       for t in eng.tiles)
        check(f"graine {graine} : au moins 5 % de racines profondes de plus",
              gros >= 1.05 * petit, f"{gros:.3f} contre {petit:.3f}")


def _lignees(graine, ete):
    """Deux lignées en damier sur les mêmes tuiles, sable et terre, de mars à fin août,
    à mi-hauteur comme au banc `lignees_racines` : au creux, la pluie lave davantage (D199).
    {(sol, gène): (survivantes, sucres gagnés l'été par pied planté)}."""
    damier = [((r, c), (0.7, 1.3)[(r // 2 + c // 2) % 2]) for r in (0, 2, 4, 6)
              for c in (1, 3, 5, 7)]
    eng = _banc([(sol, sol, valeurs, damier) for sol, valeurs in JARDIN.items()], graine, 1,
                dict.fromkeys(range(14, 27), ete), altitude=ALT_BASE)
    suivi = {(t.tile_id, h): [p for p in t.plants if p.genes["profondeur_racines"] == h]
             for t in eng.tiles for h in (0.7, 1.3)}
    gains = dict.fromkeys(suivi, 0.0)
    for semaine in range(1, 27):
        eng.tick_semaine()
        for cle, plants in suivi.items():
            if semaine >= 13:
                gains[cle] += sum(p.bilan_net for p in plants if p.is_alive) / len(plants)
    return {cle: (sum(p.is_alive for p in plants), round(gains[cle], 2))
            for cle, plants in suivi.items()}


def test_ex19():
    print("\n[H] deux lignées de plantain, 0,7 et 1,3 (EX-19)")
    for graine in GRAINES:
        lu = _lignees(graine, "sec")
        courte, profonde = lu["sable", 0.7], lu["sable", 1.3]
        check(f"graine {graine}, sable, été sec : la profonde survit et gagne plus",
              profonde[0] >= courte[0] and profonde[1] > courte[1], f"{profonde} contre {courte}")
        lu = _lignees(graine, "pluie")
        courte, profonde = lu["terre", 0.7], lu["terre", 1.3]
        check("… terre, été arrosé : la courte gagne au moins 5 % de plus",
              courte[1] >= 1.05 * profonde[1], f"{courte} contre {profonde}")


def main() -> int:
    print("=== test_racines_vivantes ===")
    for test in (test_parts, test_glisse, test_tick, test_quoi, test_prix, test_pots,
                 test_ex22, test_ex19):
        test()
    rates = [n for n, ok in _results if not ok]
    print(f"\n=== test_racines_vivantes : {len(_results) - len(rates)}/{len(_results)} OK ===")
    return 1 if rates else 0


if __name__ == "__main__":
    sys.exit(main())
