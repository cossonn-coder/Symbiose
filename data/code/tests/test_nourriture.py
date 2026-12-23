"""
SYMBIOSE — tests/test_nourriture.py
La FAIM et les FICHES (sprint ÉCONOMIE DE LA VIGUEUR ②, D192 §3).

  1. Fiches : toute espèce `fruitier` du catalogue a la sienne, et rien d'autre.
  2. Faim : dix bouchées = une grosse ; rassasié → presque rien ; elle revient.
  3. Les quatre aliments (fruit, feuille, champignon, miel) passent par la même faim.
  4. Poisons : même perte à toute faim, et ils ne rassasient pas.
  5. Les phrases du pont : ventre plein, aucun chiffre.

Lancement (depuis data/code) :  python3 -m tests.test_nourriture
"""
import contextlib
import re
import sys

from fields import init_eco
from fields.ecofields import Structure
from fields.fongique import REGISTRE_FONGIQUE, COMESTIBLE, VENENEUX, MORTEL
from plants import Tomato
from plants.base import Fruit
from plants.catalogue import PLANT_CATALOGUE, PERENNIAL_CATALOGUE
from plants.perennials import AppleTree, CherryTree
from sim import actions as A
from sim import champignon_manger as CM, corps as C, nourriture as N, vigueur as V
from tools.simserver.mots import repas_en_mots, vigueur_en_mots
from tools.simserver.server import SimServer
from world import Tile

J = "joueur_1"
_results: list[tuple[str, bool]] = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {name}" + (f" — {detail}" if detail else ""))


def proche(a, b):
    return abs(a - b) < 1e-9


def _joueur(faim=1.0):
    gs = {}
    V.ensure_player(gs, J).update(courante=100.0, max_base=1000.0)
    V.ensure_corps(gs, J)["faim"] = faim
    return gs, gs["vigueur"][J]


def _plante(cls):
    """Plante adulte et saine, gènes neutres, un fruit mûr."""
    p = Tile(tile_id="T", soil_type="terre").add_plant(cls, 2, 2)
    p.current_stage = len(cls.growth_stages) - 1
    p.vitalite = 1.0
    p.genes = {"appetence_feuille": 0.0, "appetence_fruit": 0.0}
    p.fruits = [Fruit(0, 1.0, 0.05, 1000)]
    return p


def _eco():
    return init_eco("T", 6, 8, fertilite=3.0, microbiome=3.0)


def test_fiches():
    print("\n[1] fiches")
    fruitiers = {k for k, cls in {**PLANT_CATALOGUE, **PERENNIAL_CATALOGUE}.items()
                 if cls.fruitier}
    check("une fiche par espèce fruitière, ni plus ni moins", fruitiers == set(N.FICHES),
          f"{sorted(fruitiers ^ set(N.FICHES))}")
    check("effort et valeur toujours positifs",
          all(f.effort > 0 and f.nourrit > 0 for f in N.FICHES.values()))
    eco, (gs, _) = _eco(), _joueur()
    del gs["vigueur"][J]["corps"]          # sans faim : la fiche seule
    pomme = A.manger(gs, J, _plante(AppleTree), eco, fruit_index=0)
    cerise = A.manger(gs, J, _plante(CherryTree), eco, fruit_index=0)
    check("une pomme nourrit plus qu'une cerise", pomme > cerise > 0.0,
          f"{pomme:.3f} > {cerise:.3f}")


def test_faim():
    print("\n[2] faim")
    gs, st = _joueur()
    dix = sum(V.nourrir(gs, J, 0.7) for _ in range(10))
    gs2, st2 = _joueur()
    une = V.nourrir(gs2, J, 7.0)
    check("dix bouchées = une grosse", proche(dix, une) and proche(
        st["corps"]["faim"], st2["corps"]["faim"]), f"{dix:.4f} = {une:.4f}")
    check("le gain renvoyé est le gain crédité", proche(st2["courante"], 100.0 + une))
    gs, st = _joueur()
    check("ventre vide : une petite bouchée rend presque sa valeur",
          0.97 < V.nourrir(gs, J, 1.0) < 1.0)
    total = 1.0 + V.nourrir(gs, J, 200.0)
    check("un repas énorme rend au plus RENDU_VENTRE", total <= C.RENDU_VENTRE + 1.0)
    check("rassasié : presque rien", 0.0 <= V.nourrir(gs, J, 1.0) < 0.01)
    C.avancer_semaine(st["corps"])
    apres = V.nourrir(gs, J, 1.0)
    check("la semaine suivante, on a de nouveau faim", apres > 0.5, f"{apres:.2f}")
    gs, st = _joueur()
    st["courante"] = V.vigueur_max(gs, J)
    V.nourrir(gs, J, 5.0)
    check("Vigueur pleine : pas de dépassement, mais on se rassasie",
          st["courante"] == V.vigueur_max(gs, J) and st["corps"]["faim"] < 1.0)
    gs = {}
    check("joueur sans corps : pas de faim",
          V.nourrir(gs, J, 5.0) == 5.0 and "corps" not in V.ensure_player(gs, J))


def _carpophore(gs, tag):
    """Fait pousser et manger un champignon portant `tag` (et pas l'autre famille)."""
    tile = gs["tiles"][0]
    esp = next(k for k, v in REGISTRE_FONGIQUE.items() if v.comestibilite == (tag,))
    CM.pousser_debug(gs, tile.tile_id, 0, 0, esp)
    k = next(k for k in CM.carpophores_tuile(gs, tile)[0] if k.espece == esp)
    return tile, k


def _serveur():
    srv = SimServer()
    with contextlib.redirect_stdout(sys.stderr):
        assert srv.cmd_init({"config": "smoke", "seed": 42}).get("ok")
    gs = srv.engine.game_state
    V.ensure_player(gs, J).update(courante=100.0, max_base=1000.0)
    return srv, gs


def test_quatre_aliments():
    print("\n[3] une seule faim pour les quatre aliments")
    eco = _eco()
    _, monde = _serveur()

    def champignon(gs):
        tile, k = _carpophore(monde, COMESTIBLE)
        monde["vigueur"] = gs["vigueur"]
        return CM.manger_carpophore(monde, J, tile, k.row, k.col, k.slot)["gain"]

    aliments = {
        "fruit": lambda gs: A.manger(gs, J, _plante(AppleTree), eco, fruit_index=0),
        "feuille": lambda gs: A.manger(gs, J, _plante(AppleTree), eco),
        "champignon": champignon,
        "miel": lambda gs: A.recolter_miel(gs, J, Structure("ruche", (0, 0), miel=2.0)),
    }
    for nom, manger in aliments.items():
        gains = []
        for faim in (1.0, 0.25):
            gs, st = _joueur(faim)
            gains.append(manger(gs))
            rassasie = st["corps"]["faim"] < faim
        check(f"{nom} : rassasie, et rend quatre fois moins avec quatre fois moins faim",
              rassasie and gains[0] > 0.0 and proche(gains[1], gains[0] / 4),
              f"{gains[0]:.3f} puis {gains[1]:.3f}")


def test_poisons():
    print("\n[4] poisons")
    eco = _eco()
    pertes = []
    for faim in (1.0, 0.05):
        gs, st = _joueur(faim)
        plante = _plante(Tomato)
        plante.genes["appetence_feuille"] = -0.6
        pertes.append(A.manger(gs, J, plante, eco))
        check(f"feuille toxique, faim {faim} : ne rassasie pas", st["corps"]["faim"] == faim)
    check("feuille toxique : perte d'avant, à toute faim",
          pertes[0] == pertes[1] and proche(pertes[0], -4.5), f"{pertes}")
    _, gs = _serveur()
    corps = V.ensure_corps(gs, J)
    for tag, frac in ((VENENEUX, CM.PERTE_VENENEUX), (MORTEL, CM.PERTE_MORTEL)):
        for faim in (1.0, 0.05):
            corps["faim"] = faim
            tile, k = _carpophore(gs, tag)
            r = CM.manger_carpophore(gs, J, tile, k.row, k.col, k.slot)
            check(f"champignon {tag}, faim {faim} : même perte, ne rassasie pas",
                  proche(r["perte"], frac * V.vigueur_max(gs, J)) and r["gain"] == 0.0
                  and corps["faim"] == faim)


def test_phrases():
    print("\n[5] phrases")
    check("une pomme éclatante mangée avec faim se sent",
          vigueur_en_mots(N.FICHES["pommier"].nourrit) == "la force revient")
    gs, st = _joueur()
    check("avec faim : pas de ventre plein", "ventre" not in repas_en_mots(gs, J, 1.0))
    st["corps"]["faim"] = 0.1
    check("rassasié : ventre plein", "le ventre est plein" in repas_en_mots(gs, J, 0.1))
    check("un poison ne remplit pas le ventre", "plein" not in repas_en_mots(gs, J, -4.0))
    srv, gs = _serveur()
    for tag in (COMESTIBLE, VENENEUX, MORTEL):
        V.ensure_corps(gs, J)["faim"] = 0.1
        tile, k = _carpophore(gs, tag)
        r = srv.cmd_action({"verb": "manger", "target": {
            "tile": tile.tile_id, "carpophore": [k.row, k.col, k.slot]}})["result"]
        check(f"champignon {tag} : aucun chiffre", r["applied"]
              and not re.search(r"\d", r["message"])
              and ("ventre est plein" in r["message"]) == (tag == COMESTIBLE), r["message"])


def main() -> int:
    print("=== test_nourriture ===")
    test_fiches()
    test_faim()
    test_quatre_aliments()
    test_poisons()
    test_phrases()
    rates = [n for n, ok in _results if not ok]
    print(f"\n{len(_results) - len(rates)}/{len(_results)} ok")
    return 1 if rates else 0


if __name__ == "__main__":
    sys.exit(main())
