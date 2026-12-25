"""
SYMBIOSE — tests/test_touffes.py
Les touffes qui courent (`sim/clonal.py`, sprint RELÈVE DES VIVACES, EX-36) :
  A. Vitesse   : une fois l'an, au printemps, à la vitesse de la fiche ; ni en hiver, ni la première
                 année, ni sans feuilles.
  B. Place     : clair au sol, phosphore, et rien contre un pied de la même espèce.
  C. Traversée : bambou, ortie, menthe et framboisier ressortent en face de l'allée ; les autres
                 non ; rien ne passe sous la maison.
  D. Bêche     : bêchée chaque printemps, l'allée n'est plus jamais franchie ; toutes les parcelles
                 du chemin comptent, sur les deux tuiles.
  E. Ordre     : l'ordre des tuiles ne décide rien, dans un vrai jardin compris.
  F. Clair     : la moyenne d'avril à octobre, la saison passée comptant pour un tiers.

Lancement (depuis data/code/) : python3 -m tests.test_touffes
"""

import math
import sys

from fields import init_eco
from fields.clair import SAISON_CLAIRE, clair_au_sol, relever_clair
from fields.sous_sol.reseaux import couper
from plants import PLANT_CATALOGUE as CAT
from sim import clonal
from sim.clonal import TAMPON, emettre_ramets, parcelles_du_trait, sortir_en_face
from sim.engine import Engine
from world import House, Tile

TRACANTES = ("bambou", "ortie", "menthe", "framboisier")
N = 10                      # parcelles de côté
ALLEE = 50
ENTREE_FACE = N * 50 + ALLEE      # abscisse de la tuile d'en face, cm
_results = []


def check(nom, cond, detail=""):
    _results.append((nom, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {nom}" + (f" — {detail}" if detail else ""))


def _tuile(tid, x=0.0, y=0.0):
    tile = Tile(tile_id=tid, soil_type="terre", grid_rows=N, grid_cols=N,
                origin_x_cm=float(x), origin_y_cm=float(y))
    return tile, init_eco(tid, N, N, humidite=1.2, fertilite=1.2, microbiome=0.4)


def _monde(origines=((0, 0), (ENTREE_FACE, 0)), maison=None):
    paires = [_tuile(f"T{i}", *o) for i, o in enumerate(origines)]
    gs = {"tiles": [t for t, _ in paires], "eco": {t.tile_id: e for t, e in paires},
          "scores": {}, "current_player": "joueur_1", "week": 1, "log": [], "seed": 42}
    if maison:
        gs["house"] = maison
    return gs


def _mere(tile, cle, r, c, age=3.0):
    """Une mère adulte, en feuilles, en place depuis `age` ans."""
    mere = tile.add_plant(CAT[cle], r, c)
    mere.current_stage = len(CAT[cle].growth_stages) - 1
    mere.age_years = age
    return mere


def _courir(gs, ans, seed=42, avant=lambda semaine: None):
    """`ans` années de touffes, sans le reste du jardin. Rend les pousses [(tuile, plante)]."""
    n0 = {id(p) for t in gs["tiles"] for p in t.plants}
    for semaine in range(1, 52 * ans + 1):
        avant(semaine)
        for tile in gs["tiles"]:
            emettre_ramets(tile, gs["eco"][tile.tile_id], seed, semaine,
                           gs.setdefault(TAMPON, []))
        sortir_en_face(gs)
    return [(t.tile_id, p) for t in gs["tiles"] for p in t.plants if id(p) not in n0]


def _seule(cle, ans, mere=None, eco=None, semaines=None):
    """Les pousses d'une mère au milieu d'une tuile, retirées à mesure : (semaine, distance)."""
    tile, terre = _tuile("T0")
    m = _mere(tile, cle, N // 2, N // 2, **(mere or {}))
    if eco:
        eco(terre)
    vues = []
    for semaine in semaines or range(1, 52 * ans + 1):
        emettre_ramets(tile, terre, 42, semaine)
        vues += [(semaine, math.hypot(p.x_cm - m.x_cm, p.y_cm - m.y_cm))
                 for p in tile.plants if p is not m]
        tile.plants[:] = [m]
        m.stress_memory = 0.0
    return vues


def test_vitesse():
    print("\n[A] vitesse")
    for cle in ("bambou", "ortie"):
        vues = _seule(cle, 20)
        v = CAT[cle].vitesse_touffe_cm
        check(f"{cle} : une pousse par an, à {v:.0f} cm", len(vues) == 20
              and all(abs(d - v) < 1e-6 for _, d in vues), f"{len(vues)} en 20 ans")
    vues = _seule("achillee", 60)
    avance = sum(d for _, d in vues) / 60
    check("achillée, lente : une tous les deux ou trois ans, à 40 cm",
          all(abs(d - 40.0) < 1e-6 for _, d in vues) and 14.0 < avance < 26.0,
          f"{avance:.0f} cm par an [60 ans, un pied]")
    check("trèfle et fraisier : au plus quatre et trois pousses par an",
          CAT["trefle"].stolons_par_an == 4 and CAT["fraisier"].stolons_par_an == 3
          and 0 < len(_seule("trefle", 10)) <= 40 and 0 < len(_seule("fraisier", 10)) <= 30)
    sem = {(s - 1) % 52 + 1 for cle in CAT for s, _ in _seule(cle, 12)}
    check("toutes au printemps", sem and sem <= set(range(1, 14)), f"semaines {sorted(sem)}")
    check("rien la première année", not _seule("bambou", 3, dict(age=0.5)))
    tile, eco = _tuile("T0")
    _mere(tile, "bambou", 5, 5).feuillage = 0.2
    check("rien sans feuilles", not any(emettre_ramets(tile, eco, 42, s) for s in range(1, 53)))
    muettes = [c for c in ("lavande", "tomate", "figuier") if c in CAT and _seule(c, 12)]
    check("lavande et tomate ne courent pas", not muettes, str(muettes))


def test_place():
    print("\n[B] place")
    def ombre(eco): eco.clair = [[0.2] * N for _ in range(N)]
    def pauvre(eco): eco.p.data = [[0.5] * N for _ in range(N)]
    def plein(eco): eco.couverture_sol.data = [[0.9] * N for _ in range(N)]
    check("trèfle : rien à l'ombre", not _seule("trefle", 10, eco=ombre))
    check("menthe : l'ombre ne l'arrête pas", len(_seule("menthe", 10, eco=ombre)) == 10)
    check("ortie : rien sur une terre pauvre en phosphore", not _seule("ortie", 10, eco=pauvre))
    check("menthe : le phosphore ne l'arrête pas", len(_seule("menthe", 10, eco=pauvre)) == 10)
    check("rien sur un tapis fermé", not _seule("bambou", 10, eco=plein))
    # La touffe avance par son bord : jamais deux pieds à moins de `ECART_CM`.
    gs = _monde(((0, 0),))
    _mere(gs["tiles"][0], "trefle", 5, 5)
    for p in (vues := _courir(gs, 1)):
        p[1].age_years, p[1].current_stage = 3.0, 1
    vues += _courir(gs, 12)
    pieds = gs["tiles"][0].plants
    ecart = min(math.hypot(a.x_cm - b.x_cm, a.y_cm - b.y_cm)
                for i, a in enumerate(pieds) for b in pieds[:i])
    check("deux pieds de trèfle gardent leur distance", len(vues) > 3 and
          ecart >= clonal.ECART_CM - 1e-6, f"{len(pieds)} pieds, {ecart:.0f} cm au plus près")


def _bord(cle, seed, beche=None, maison=None, ans=12):
    """Une mère à la dernière colonne, l'allée devant elle ; le nombre de pousses en face."""
    gs = _monde(maison=maison)
    _mere(gs["tiles"][0], cle, 5, N - 1)
    def avant(semaine):
        gs["tiles"][0].plants[0].stress_memory = 0.0
        if beche and semaine % 52 == 1:       # chaque année, la même semaine de printemps
            for t, r, c in beche:
                couper(gs["eco"][t], r, c)
        for eco in gs["eco"].values():        # le compteur vieillit AVANT les touffes (8d, 9e)
            if eco.coupes is not None:
                eco.coupes = [[None if a is None else a + 1 for a in l] for l in eco.coupes]
    return sum(t == "T1" for t, _ in _courir(gs, ans, seed, avant))


def test_traversee():
    print("\n[C] traversée")
    for cle in TRACANTES:
        n = [_bord(cle, g) for g in (42, 7, 2026)]
        check(f"{cle} ressort en face", all(n), f"{n} [douze ans, graines 42, 7, 2026]")
    traversent = {c for c, cls in CAT.items() if cls.passe_sous_allee}
    check("elles sont quatre", traversent == set(TRACANTES), str(sorted(traversent)))
    autres = [c for c in ("fraisier", "trefle", "lierre", "achillee") if _bord(c, 42)]
    check("fraisier, trèfle, lierre et achillée restent chez eux", not autres, str(autres))
    # Une maison entre les deux tuiles : rien dessous.
    gs = _monde(((0, 0), (600, 0)))
    maison = House(center_x_cm=550.0, center_y_cm=250.0, width_cm=100.0, depth_cm=500.0)
    libre = _monde(((0, 0), (600, 0)))
    n = []
    for monde, toit in ((libre, None), (gs, maison)):
        if toit:
            monde["house"] = toit
        _mere(monde["tiles"][0], "bambou", 5, N - 1)
        def repos(_s, m=monde): m["tiles"][0].plants[0].stress_memory = 0.0
        n.append(sum(t == "T1" for t, _ in _courir(monde, 20, avant=repos)))
    check("rien ne passe sous la maison", n[0] > 0 and n[1] == 0, f"{n[0]} sans maison, {n[1]} avec")


def test_beche():
    print("\n[D] bêche")
    check("trait droit : trois parcelles", parcelles_du_trait(25, 25, 125, 25)
          == {(0, 0), (0, 1), (0, 2)})
    check("trait en biais : le coin frôlé compte", parcelles_du_trait(40, 10, 60, 60)
          == {(0, 0), (0, 1), (1, 1)}, str(sorted(parcelles_du_trait(40, 10, 60, 60))))
    check("trait vers l'arrière : les mêmes", parcelles_du_trait(60, 60, 40, 10)
          == parcelles_du_trait(40, 10, 60, 60))
    colonne = lambda t, c: [(t, r, c) for r in range(N)]
    for cle in TRACANTES:
        n = [_bord(cle, g, colonne("T0", N - 1)) for g in (42, 7, 2026)]
        check(f"{cle} : aucune traversée, bord bêché chaque printemps", not any(n), str(n))
    # Le chemin compte des deux côtés : bêcher le bord d'en face suffit aussi.
    n = [_bord("bambou", g, colonne("T1", 0)) for g in (42, 7, 2026)]
    check("bambou : le bord d'en face bêché l'arrête aussi", not any(n), str(n))
    n = [_bord("bambou", g, colonne("T1", N - 1)) for g in (42, 7, 2026)]
    check("bêcher ailleurs ne coupe rien", all(n), str(n))


def test_ordre():
    print("\n[E] ordre des tuiles")
    vus = []
    for sens in (1, -1):
        # Deux bambous face à face visent la même place : le premier servi la prendrait.
        gs = _monde(((0, 0), (ENTREE_FACE, 0), (2 * ENTREE_FACE, 0)))
        for i, tile in enumerate(gs["tiles"]):
            for r in (2, 5, 8):
                _mere(tile, "bambou", r, 0 if i else N - 1)
                _mere(tile, "ortie", r, N - 1 if i < 2 else 0)
        gs["tiles"].reverse() if sens < 0 else None
        vus.append(sorted((t, p.name, p.x_cm, p.y_cm) for t, p in _courir(gs, 6)))
    en_face = sum(1 for x in vus[0])
    check("touffes seules : mêmes pousses, au bit près", vus[0] == vus[1] and en_face > 20,
          f"{en_face} pousses")
    # Dans un vrai jardin, tick entier : deux ans, trois tuiles.
    jardins = []
    for sens in (1, -1):
        gs = _monde(((0, 0), (ENTREE_FACE, 0), (2 * ENTREE_FACE, 0)))
        for i, tile in enumerate(gs["tiles"]):
            _mere(tile, "bambou", 5, 0 if i else N - 1)
            _mere(tile, "menthe", 8, N - 1 if i < 2 else 0)
            _mere(tile, "ortie", 2, N - 1 if i < 2 else 0)
        gs["tiles"].reverse() if sens < 0 else None
        moteur, passages = Engine(gs), 0
        for _ in range(116):
            passages += sum("sous l'allée" in l for l in moteur.tick_semaine())
            gs["log"].clear()
        jardins.append((passages, sorted((t.tile_id, p.name, p.x_cm, p.y_cm, p.vitalite)
                                         for t in gs["tiles"] for p in t.plants)))
    check("jardin entier, deux ans : le même, au bit près", jardins[0] == jardins[1],
          f"{jardins[0][0]} et {jardins[1][0]} traversées, {len(jardins[0][1])} plantes")
    check("il y avait des traversées", jardins[0][0] > 0)


def test_clair():
    print("\n[F] clair au sol")
    _, eco = _tuile("T0")
    check("rien de relevé : la place est claire", clair_au_sol(eco, 0, 0) == 1.0)
    for s in range(1, 53):
        eco.lumiere.data = [[0.6 if s in SAISON_CLAIRE else 0.0] * N for _ in range(N)]
        relever_clair(eco, s)
    check("l'hiver ne compte pas", abs(clair_au_sol(eco, 3, 3) - 0.6) < 1e-9)
    eco.lumiere.data = [[0.2] * N for _ in range(N)]
    for s in range(3, 13):                    # dix semaines à 0,2 contre un poids passé de dix
        relever_clair(eco, s)
    check("la saison passée pèse un tiers de saison", abs(clair_au_sol(eco, 3, 3) - 0.4) < 1e-9,
          f"{clair_au_sol(eco, 3, 3):.3f}")


if __name__ == "__main__":
    for test in (test_vitesse, test_place, test_traversee, test_beche, test_ordre, test_clair):
        test()
    rates = [n for n, ok in _results if not ok]
    print(f"\n[touffes] {len(_results) - len(rates)}/{len(_results)} — "
          f"{'PASS' if not rates else 'FAIL : ' + ' ; '.join(rates)}")
    sys.exit(1 if rates else 0)
