"""
SYMBIOSE — tests/test_sous_sol.py
Le SOUS-SOL COMMUN (sprint sous-sol commun ②) : les cellules du monde et le partage.
Conception : `docs/champs/sol/conception_sous_sol_commun.md`, points 1 à 4.

  A. Cellules  : poids denses au pied, somme 1, racines chez la voisine et sous l'allée.
  B. Isolement : tuiles qui se chevauchent ou mal calées, chacune dans son repère.
  C. Maison    : rien dessous ; un pied planté dessous garde sa tuile ; jamais de liste vide.
  D. Hors tuile: allée, ceinture, prairie sans ceinture ; état prêt pour le JSON.
  E. Service   : aucun ordre de passage, jamais plus que présent, faim d'azote, prorata.
  F. Jardin    : l'ordre des tuiles ne décide rien ; la parcelle d'en face se vide.
  G. Pots      : même demande de minéraux que `plant_uptake`, et la terre autour ne les
     nourrit pas.

L'eau a son propre service depuis le sprint trois profondeurs ③ : `tests/test_soif.py`.
Ce que l'eau et la roche font des minéraux du milieu et du fond : `tests/test_mineraux.py`.

Lancement (depuis data/code/) :  python3 -m tests.test_sous_sol
"""
import json
import sys

from fields import init_eco
from fields.ecofields.nutriments import equilibre_roche
from fields.sous_sol import RESSOURCES, racines_de, servir, sous_sol_du_monde
from fields.sous_sol.cellules import TERRE_HORS_TUILE
from fields.sous_sol.eau import en_mm, parts_moyennes
from plants import AppleTree, Clover, Sunflower, Tomato
from sim.engine import Engine
from sim.engine.prelevement import Partage
from sim.nutrition_plante import nutrition_plante
from world import House, Tile
from world.container import make_container, planter_dans

# Les dix nombres d'une demande : le haut, puis le milieu et le fond.
PLACES = (*RESSOURCES, *(f"{nom} {etage}" for etage in ("milieu", "fond") for nom in "npk"))
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail else ""))


def _monde(origines, plantes=(), *, maison=None, ceinture=None, sols=None, dim=6):
    """Tuiles `dim`×`dim` aux `origines` (x, y) en cm. `plantes` = [(tuile, espèce, r, c)],
    au stade adulte."""
    tiles, ecos = [], {}
    for i, (x, y) in enumerate(origines):
        sol = sols[i] if sols else "terre"
        tiles.append(Tile(tile_id=f"T{i}", soil_type=sol, grid_rows=dim, grid_cols=dim,
                          origin_x_cm=float(x), origin_y_cm=float(y)))
        ecos[f"T{i}"] = init_eco(f"T{i}", dim, dim, humidite=1.2, fertilite=1.0,
                                 microbiome=0.4, soil_type=sol, heterogene=True)
    posees = []
    for i, espece, r, c in plantes:
        p = tiles[i].add_plant(espece, r, c)
        p.current_stage = min(2, len(espece.growth_stages) - 1)
        posees.append(p)
    gs = {"tiles": tiles, "eco": ecos, "scores": {}, "current_player": "j",
          "week": 14, "log": [], "seed": 42}
    if maison is not None:
        gs["house"] = maison
    if ceinture is not None:
        gs["ceinture"] = ceinture
    return Engine(gs), posees


def _pommier(eng, i, r, c):
    p = eng.tiles[i].add_plant(AppleTree, r, c)
    p.age_years = 12.0
    p.current_stage = len(AppleTree.growth_stages) - 1
    from sim.precroissance import pre_croitre
    pre_croitre(p, 42, 12)
    return p


def _cellules(eng, plante, i=0):
    """{(ligne, colonne) du monde: poids} des racines d'une plante de la tuile i."""
    sol = sous_sol_du_monde(eng.game_state)
    return {sol.monde[n]: w for n, w in racines_de(plante, eng._eco(eng.tiles[i]))}


def test_cellules():
    print("\n[A] cellules et poids")
    # Deux tuiles côte à côte (colonnes 0-5 et 7-12), une allée d'une cellule entre elles.
    eng, _ = _monde([(0, 0), (350, 0)])
    p = _pommier(eng, 0, 3, 5)
    lu = _cellules(eng, p)
    check("les poids font 1", abs(sum(lu.values()) - 1.0) < 1e-12, f"{len(lu)} cellules")
    check("le pied est la cellule la plus dense", max(lu, key=lu.get) == (3, 5))
    check("racines sous l'allée ET chez la voisine",
          any(c == 6 for _, c in lu) and any(c >= 7 for _, c in lu))
    sol = sous_sol_du_monde(eng.game_state)
    voisine = [n for n, _ in racines_de(p, eng._eco(eng.tiles[0]))
               if n < len(sol.lieux) and sol.lieux[n][0] is eng.game_state["eco"]["T1"]]
    check("chez la voisine, la cellule EST sa parcelle", bool(voisine) and all(
        sol.monde[n] == (sol.lieux[n][1], sol.lieux[n][2] + 7) for n in voisine))
    check("liste gardée tant que rien ne change",
          racines_de(p, eng.game_state["eco"]["T0"]) is racines_de(p, eng.game_state["eco"]["T0"]))
    # Même place dans une AUTRE tuile : la liste gardée ne doit pas suivre.
    avant = set(lu)
    eng.tiles[0].plants.remove(p)
    eng.tiles[1].plants.append(p)
    check("plante changée de tuile à la même place : autres cellules",
          set(_cellules(eng, p, 1)) == {(l, c + 7) for l, c in avant})


def test_isolement():
    print("\n[B] tuiles isolées")
    cas = {"même origine": [(0, 0), (0, 0)], "chevauchement partiel": [(0, 0), (250, 100)],
           "origine mal calée": [(20, 0)]}
    for nom, origines in cas.items():
        eng, _ = _monde(origines)
        p = _pommier(eng, 0, 3, 5)
        sol = sous_sol_du_monde(eng.game_state)
        numeros = [n for n, _ in racines_de(p, eng.game_state["eco"]["T0"])]
        check(f"{nom} : les racines restent dans leur tuile",
              all(n < len(sol.lieux) and sol.lieux[n][0] is eng.game_state["eco"]["T0"]
                  for n in numeros) and not sol.hors, f"{len(numeros)} parcelles")
    eng, _ = _monde([(0, 0), (250, 100), (900, 0)])
    sol = sous_sol_du_monde(eng.game_state)
    check("une troisième tuile, à l'écart et calée, reste reliée",
          [f.isolee for f in sol.fenetres] == [True, True, False])
    eng, _ = _monde([(0, 0), (300, 0)])
    check("deux tuiles qui se touchent ne se chevauchent pas",
          not any(f.isolee for f in sous_sol_du_monde(eng.game_state).fenetres))


def test_maison():
    print("\n[C] maison")
    maison = House(center_x_cm=450.0, center_y_cm=150.0, width_cm=300.0, depth_cm=300.0)
    x0, y0, x1, y1 = maison.footprint_bounds           # colonnes 6 à 11, lignes 0 à 5
    eng, _ = _monde([(0, 0)], maison=maison)
    p = _pommier(eng, 0, 3, 5)                          # au pied du mur
    lu = _cellules(eng, p)
    dessous = [q for q in lu if x0 <= q[1] * 50 + 25 < x1 and y0 <= q[0] * 50 + 25 < y1]
    check("aucune racine sous la maison, d'autres passent à côté",
          not dessous and any(l > 5 or l < 0 for l, _ in lu), f"{len(lu)} cellules")
    # Une tuile en partie sous la maison (bancs `foret_ports`, `houppiers`…).
    eng, _ = _monde([(200, 0)], maison=maison)          # colonnes 4 à 9 du monde
    dehors, dedans = _pommier(eng, 0, 3, 0), _pommier(eng, 0, 3, 4)
    lu = _cellules(eng, dehors)
    check("pied dehors : rien sous la maison, même dans sa tuile",
          all(not (6 <= c < 12 and 0 <= l < 6) for l, c in lu))
    lu = _cellules(eng, dedans)
    check("pied dessous : garde les parcelles de sa tuile",
          lu and all(4 <= c < 10 and 0 <= l < 6 for l, c in lu), f"{len(lu)} parcelles")
    # Pied hors de l'emprise, mais dont la seule parcelle est comptée dessous.
    etroite = House(center_x_cm=175.0, center_y_cm=175.0, width_cm=20.0, depth_cm=20.0)
    eng, (t,) = _monde([(0, 0)], [(0, Tomato, 3, 3)], maison=etroite)
    t.current_stage, t.x_cm, t.y_cm = 0, 155.0, 155.0
    check("jamais de liste vide : au pire la parcelle du pied",
          _cellules(eng, t) == {(3, 3): 1.0})


def test_hors_tuile():
    print("\n[D] terre hors tuile")
    ceinture = [{"cote": i, "type": t} for i, t in
                enumerate(("foret", "riviere", "falaise", "friche"))]
    eng, _ = _monde([(0, 0), (350, 0)], ceinture=ceinture)
    sol = sous_sol_du_monde(eng.game_state)
    for q, nom in {(2, 6): "allee", (-1, 2): "foret", (2, 13): "riviere",
                   (6, 2): "falaise", (2, -1): "friche"}.items():
        h = sol.hors[sol.cellule(*q) - len(sol.lieux)]
        eau, mineraux = TERRE_HORS_TUILE[nom]
        # Trois profondeurs ② : c'est la PART DE RÉSERVE des tuiles qui se transmet, étage
        # par étage (l'échelle 0-3 n'est pas linéaire) ; dessous, l'écart est moitié moindre.
        parts = parts_moyennes(eng.game_state["eco"].values())
        attendu = [min(1.6, part * f) for part, f in
                   zip(parts, (eau, (1 + eau) / 2, (1 + eau) / 2))]
        lu = (en_mm(h["eau"], 1.9, 28.0, 16.8) / 28.0, h["mm_milieu"] / 56.0, h["mm_fond"] / 196.0)
        check(f"{nom} en {q}", abs(h["n"] - equilibre_roche("terre")[0] * mineraux) < 1e-12
              and all(abs(a - b) < 1e-9 for a, b in zip(lu, attendu)),
              "eau " + " / ".join(f"{x:.2f}" for x in lu) + f" N {h['n']:.2f}")
    h = sol.hors[0]
    eq, h["n"] = h["n"], 0.0
    sol.avancer_semaine(ceinture)
    check("les minéraux reviennent de 3 % de l'écart par semaine",
          abs(h["n"] - 0.03 * eq) < 1e-12, f"{h['n']:.4f}")
    eng, _ = _monde([(0, 0)])
    sol = sous_sol_du_monde(eng.game_state)
    n = sol.cellule(2, -1)
    # Nourriture et racines ① : trois étages, chacun rapporté à l'équilibre du haut.
    *etages, reseau, n_etages, _ = sol.richesse(n)
    lu = [x for etage in etages for x in etage]
    check("sans ceinture : prairie, une terre ordinaire à ses trois étages",
          (reseau, n_etages) == (0.0, 3)
          and all(abs(x - y) < 1e-12 for x, y in zip(lu, (1, 1, 1, .5, .6, 1, .25, .4, 1.2)))
          and sol.terre_hors(sol.hors[-1]["cote"]) == TERRE_HORS_TUILE["prairie"])
    _pommier(eng, 0, 3, 3)
    for _ in range(3):
        eng.tick_semaine()
    etat = eng.game_state["sous_sol"]
    check("l'état se relit tel quel après le JSON", etat["hors"]
          and json.loads(json.dumps(etat)) == etat, f"{len(etat['hors'])} cellules")
    # Index rebâti (reprise d'une partie) : la terre hors tuile garde ses stocks.
    copie = json.loads(json.dumps(etat))
    eng.game_state["sous_sol"] = json.loads(json.dumps(etat))
    sous_sol_du_monde(eng.game_state)
    check("index rebâti : mêmes stocks hors tuile", eng.game_state["sous_sol"] == copie)


def _demandes(eng, ordre=1):
    """Un prélèvement seul, les plantes prises dans l'ordre donné. Rend (reçu par plante,
    total demandé par cellule, manques, sous-sol)."""
    sol = sous_sol_du_monde(eng.game_state)
    sol.avancer_semaine(None)
    partage = Partage(sol)
    paires = [(p, eng._eco(t)) for t in eng.tiles for p in t.plants][::ordre]
    dem = [(p, eco, partage.demander(p, eco)) for p, eco in paires]
    totaux = partage.totaux()
    par_cellule = {sol.monde[n]: tuple(d) for n, d in totaux.items()}
    manques = servir(sol, totaux)
    recu = {}
    for p, eco, demandes in dem:
        recu[(p.name, eco.tile_id, p.position)] = [
            tuple(x * y for x, y in zip(d, manques.get(n, (1.0,) * len(PLACES))))
            for (n, _), d in zip(racines_de(p, eco), demandes)]
    return recu, par_cellule, manques, sol


PLANTES = [(0, Tomato, 2, 5), (0, Clover, 3, 4), (0, Sunflower, 3, 5), (1, Tomato, 2, 0),
           (1, Clover, 3, 0), (1, Clover, 3, 1)]


def _racines_en(eng, tid, pos):
    p = next(p for t in eng.tiles if t.tile_id == tid for p in t.plants if p.position == pos)
    return racines_de(p, eng.game_state["eco"][tid])


def _grilles(eco):
    """Les dix grilles où l'on puise, dans l'ordre de `PLACES`."""
    return [eco.get_field(nom).data for nom in RESSOURCES] + [
        grille for etage in eco.mineraux for grille in etage]


def _sols(eng):
    return [_grilles(eco) for eco in eng.game_state["eco"].values()]


def test_service():
    print("\n[E] service")
    mondes = []
    for ordre in (1, -1):
        eng, _ = _monde([(0, 0), (350, 0)], PLANTES)
        _pommier(eng, 0, 4, 4)
        for eco in eng.game_state["eco"].values():      # terre presque vide : il en manque
            for grille in (eco.n.data, eco.p.data, *eco.mineraux[0], *eco.mineraux[1]):
                for ligne in grille:
                    ligne[:] = [v * 0.01 for v in ligne]
        avant = [[[l[:] for l in d] for d in t] for t in _sols(eng)]
        recu, par_cellule, manques, sol = _demandes(eng, ordre)
        hors = sorted((h["ligne"], h["colonne"], h["eau"], h["n"], h["p"], h["k"],
                       *h["npk_milieu"], *h["npk_fond"]) for h in sol.hors)
        mondes.append((recu, par_cellule, _sols(eng), hors))
    check("plantes prises à l'envers : même service, au bit près", mondes[0] == mondes[1],
          f"{len(manques)} cellules où il manque")
    check("il manquait bien quelque chose", bool(manques))
    apres = _sols(eng)
    check("aucun stock négatif", all(v >= 0.0 for t in apres for d in t for l in d for v in l)
          and all(v >= 0.0 for h in hors for v in h[2:]))
    # Ce que les plantes reçoivent sur les tuiles = ce que les tuiles ont perdu.
    n_parcelles = len(sol.lieux)
    for k, nom in enumerate(PLACES):
        perdu = sum(x - y for ta, tb in zip(avant, apres)
                    for la, lb in zip(ta[k], tb[k]) for x, y in zip(la, lb))
        donne = sum(d[k] for (_, tid, pos), l in recu.items()
                    for (n, _), d in zip(_racines_en(eng, tid, pos), l) if n < n_parcelles)
        check(f"{nom} : reçu = retiré du sol", abs(perdu - donne) < 1e-9 and perdu > 0.0,
              f"{perdu:.5f}")

    # Prorata et faim d'azote : deux semis sur UNE parcelle.
    eng, (a, b) = _monde([(0, 0)], [(0, Tomato, 2, 2), (0, Clover, 2, 2)])
    a.current_stage = b.current_stage = 0                # une seule cellule de racines
    eco = eng.game_state["eco"]["T0"]
    eco.n.set(2, 2, 10.0)
    riche, *_ = _demandes(eng)                           # tout le monde servi = la demande
    eco.n.set(2, 2, 0.004)
    maigre, _, manques, _ = _demandes(eng)
    da, db, ra, rb = (recu[(p.name, "T0", (2, 2))][0][RESSOURCES.index("n")]
                      for recu in (riche, maigre) for p in (a, b))
    check("s'il en manque, chacune reçoit au prorata de sa demande",
          len(manques) == 1 and da + db > 0.004 and abs(ra * db - rb * da) < 1e-12
          and abs(ra + rb - 0.004) < 1e-12, f"{ra:.5f} et {rb:.5f} pour 0,004 présent")
    eco.n.set(2, 2, 1.0)
    eco.deposer_litiere(2, 2, "bois", 1000.0)
    recu, *_ = _demandes(eng)
    check("l'azote pris par le bois frais n'est pas servi",
          eco.n.at_plot(2, 2) == 1.0 and recu[(a.name, "T0", (2, 2))][0][RESSOURCES.index("n")] == 0.0)


def _etat(eng):
    return {t.tile_id: ([(p.name, p.position, p.reserves, p.growth_factor, p.feuillage,
                          p.nutrition_sentie) for p in t.plants],
                        _grilles(eng._eco(t)))
            for t in eng.tiles}


def test_jardin():
    print("\n[F] jardin")
    origines = [(0, 0), (350, 0), (0, 350)]
    mondes = []
    for envers in (False, True):
        eng, _ = _monde(origines, PLANTES + [(2, Tomato, 0, 2), (2, Clover, 0, 4)],
                        sols=("terre", "argile", "sable"))
        _pommier(eng, 0, 5, 5)                          # au coin : racines chez les deux autres
        if envers:
            eng.game_state["tiles"].reverse()
        for _ in range(8):
            eng.tick_semaine()
        mondes.append(_etat(eng))
    check("huit semaines, tuiles à l'envers : même jardin, au bit près",
          mondes[0] == mondes[1])

    # Une plante au bord vide la parcelle d'EN FACE.
    pertes = {}
    for plante in (False, True):
        eng, _ = _monde([(0, 0), (350, 0)])
        if plante:
            _pommier(eng, 0, 3, 5)
        en_face = eng.game_state["eco"]["T1"]
        avant = en_face.n.at_plot(3, 0)
        eng._prelever([[], []], "ete", 14)
        pertes[plante] = avant - en_face.n.at_plot(3, 0)
    check("un pommier au bord puise dans la parcelle d'en face",
          pertes[False] == 0.0 and pertes[True] > 0.0, f"N −{pertes[True]:.5f}")

    # … et ressent sa richesse : même pommier, terre pauvre en phosphore chez lui (ce
    # qu'un arbre réclame le plus, `BESOIN` au stade 0), en face riche ou non.
    recu = {}
    for riche in (False, True):
        eng, _ = _monde([(0, 0), (350, 0)])
        p = _pommier(eng, 0, 3, 5)
        for tid, v in (("T0", 0.1), ("T1", 1.5 if riche else 0.1)):
            eng.game_state["eco"][tid].p.fill(v)
        eng._prelever([[], []], "ete", 14)
        recu[riche] = p.nutrition_sentie
    check("la terre soignée d'en face le nourrit", recu[True][0] > recu[False][0],
          f"{recu[False]} → {recu[True]}")
    # La croissance lit la nourriture GARDÉE, pas le sol d'après (la voisine a pu bouger).
    # Ses racines ont glissé juste après cette mesure : on la refait avec celles d'avant.
    p.racines_vivantes = None
    check("nourriture gardée = mesure sur le sol juste servi",
          p.nutrition_sentie == nutrition_plante(p, eng.game_state["eco"]["T0"]))


def test_pots():
    print("\n[G] pots")
    # Une plante, une cellule : la demande de minéraux du jardin = `plant_uptake`, celui
    # des pots (qui boit aussi, dans son seul étage : le jardin boit dans `boire.py`).
    eng, (t,) = _monde([(0, 0)], [(0, Tomato, 2, 2)])
    t.current_stage, t.shade_memory, t.drought_memory = 0, 0.4, 0.3
    t.root_herbivory_memory = 0.5
    eco = eng.game_state["eco"]["T0"]
    eco.profil = ("terre", "roche", "roche")      # un seul étage à racines, comme un pot
    eco.reseaux["racines"][2][2] = 0.4
    eco.humidite.set(2, 2, 2.6)
    eco.temperature_sol.fill(20.0)      # terre douce : le froid ne freine que la pleine terre
    avant = [eco.get_field(nom).at_plot(2, 2) for nom in RESSOURCES]
    _demandes(eng)
    jardin = [a - eco.get_field(nom).at_plot(2, 2) for a, nom in zip(avant, RESSOURCES)]
    for a, nom in zip(avant, RESSOURCES):
        eco.get_field(nom).set(2, 2, a)
    eco.plant_uptake(2, 2, 0, shade_memory=0.4, drought_memory=0.3,
                     root_herbivory_memory=0.5,
                     root_loss_tolerance=Tomato.root_loss_tolerance_base,
                     mycorhization=t.gene("mycorhization"))
    pot = [a - eco.get_field(nom).at_plot(2, 2) for a, nom in zip(avant, RESSOURCES)]
    check("sur la roche dès 20 cm, une plante seule prend ce que prend `plant_uptake`",
          all(abs(x - y) < 1e-12 for x, y in zip(jardin, pot))
          and jardin[RESSOURCES.index("n")] > 0.0,
          " ".join(f"{x:.5f}" for x in jardin))

    # Un pot garde ses parois : la terre autour, riche ou vide, ne change rien.
    etats = []
    for n in (0.0, 3.0):
        eng, _ = _monde([(0, 0)], [(0, Tomato, 2, 3)])
        ctn = make_container("pot", "terreau", 10.0, 125.0, 125.0)
        p = planter_dans(ctn, Tomato)
        eng.game_state["containers"] = [ctn]
        eng.game_state["eco"]["T0"].n.fill(n)
        for _ in range(6):
            eng.tick_semaine()
        etats.append((p.current_height, p.growth_factor, p.drought_memory,
                      [ctn.eco.get_field(nom).data for nom in RESSOURCES]))
    check("plante en pot : la terre voisine ne change rien", etats[0] == etats[1])
    check("plante en pot : ses racines restent dans le pot",
          all(n < ctn.eco.rows * ctn.eco.cols for n, _ in racines_de(p, ctn.eco)))


def main() -> int:
    print("=== test_sous_sol ===")
    for test in (test_cellules, test_isolement, test_maison, test_hors_tuile,
                 test_service, test_jardin, test_pots):
        test()
    rates = [n for n, ok in _results if not ok]
    print(f"\n=== test_sous_sol : {len(_results) - len(rates)}/{len(_results)} OK ===")
    return 1 if rates else 0


if __name__ == "__main__":
    sys.exit(main())
