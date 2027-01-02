"""
SYMBIOSE — tests/test_reserve.py
RÉCOLTE GARDÉE ② (D137) : la réserve vieillit, sèche, se mange, se sème, se composte.

  1. Garde et fraîcheur, organe par organe ; le séché dure.
  2. Manger : × fraîcheur, faim, goût ; gâté et « qui sèche » refusés ; bouchée toxique.
  3. Sécher : ce qui se sèche, une seule fois.
  4. Graines : la bonne lignée, le fruit stérile, l'arbre, sans bac.
  5. Compost : masse conservée, premier bac dans l'ordre des tuiles, sans bac.
  6. Prix et refus : jamais de dépense sur un refus, du travail sinon.
  7. Carnet : chaque première fois une seule fois ; bout en bout par le serveur.
  8. Déterminisme sur deux passes ; aucun effet sur un monde sans réserve.

Lancement (depuis data/code) :  python3 -m tests.test_reserve
"""
import contextlib
import copy
import sys

from fields import init_eco
from fields.ecofields import Structure
from plants import PLANT_CATALOGUE, PERENNIAL_CATALOGUE
from plants.base import Fruit
from sim import actions as A, corps, gout, reserve, vigueur as V
from sim.actions import reserve_gestes as G
from sim.carnet import carnet_lire
from sim.engine import Engine
from sim.evenements import evenements
from sim.maitrise import ensure_player_maitrise
from sim.premieres_fois import GRAINE_CHOISIE, PERTE, SECHAGE_REUSSI
from sim.recolte_fiches import FICHES, RIEN
from sim.seeds import PlayerSeedBank
from tools.simserver.server import SimServer
from world import Tile

J = "joueur_1"
ETE = 20
CATALOGUE = {**PLANT_CATALOGUE, **PERENNIAL_CATALOGUE}
_results: list[tuple[str, bool]] = []


def check(nom, cond, detail=""):
    _results.append((nom, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {nom}" + (f" — {detail}" if detail else ""))


def proche(a, b):
    return abs(a - b) < 1e-9


def _garni(cle, nombre=3, bacs=("T1",)):
    """Un lot frais de `cle`, cueilli à l'instant par le vrai geste ; deux tuiles, un bac sur
    chacune de `bacs`."""
    tuiles = [Tile(tile_id=t, soil_type="terre") for t in ("T0", "T1")]
    gs = {"tiles": tuiles, "current_player": J, "week": ETE, "log": [], "seed": 42,
          "eco": {t.tile_id: init_eco(t.tile_id, 6, 8, fertilite=3.0, microbiome=3.0)
                  for t in tuiles},
          "player_seed_bank": PlayerSeedBank()}
    for t in bacs:
        gs["eco"][t].structures.append(Structure(kind="bac", plot=(0, 0)))
    V.ensure_corps(gs, J)
    ensure_player_maitrise(gs, J)["objets"]["récolte"] = {"palier": 5, "preuves": 0}
    p = tuiles[0].add_plant(CATALOGUE[cle], 2, 3)
    p.current_stage = len(CATALOGUE[cle].growth_stages) - 1
    p.floraison = 1.0
    if FICHES[cle].organe == "fruit":
        p.fruits = [Fruit(0, 1.0, 0.05, nombre)]
    assert A.recolter(gs, J, p, gs["eco"]["T0"]).nombre
    lot, = reserve.lots(gs, J)
    return gs, lot


def _semaines(gs, n):
    """`n` pas hebdomadaires de la réserve seule, comme en fin de tick."""
    lignes = []
    for _ in range(n):
        lignes += reserve.tick_reserve(gs)
        gs["week"] += 1
    return lignes


def _vigueur(gs):
    return V.ensure_player(gs, J)["courante"]


def test_garde():
    print("\n[1] garde et fraîcheur")
    faux = []
    for cle, f in FICHES.items():
        if f.organe == RIEN:
            continue
        gs, lot = _garni(cle)
        _semaines(gs, f.garde - 1)
        avant = lot["etat"]
        _semaines(gs, 1)
        if (avant, lot["etat"]) != (reserve.FRAIS, reserve.GATE):
            faux.append(cle)
    check("chaque espèce tient sa garde, puis se gâte", not faux, faux)
    gs, lot = _garni("pommier")                      # garde 20
    vues = []
    for _ in range(20):
        vues.append(reserve.fraicheur(lot, gs["week"]))
        _semaines(gs, 1)
    check("fraîche la première moitié, puis en baisse, jamais sous la moitié",
          vues[:11] == [1.0] * 11 and all(a > b > 0.5 for a, b in zip(vues[10:], vues[11:])))
    check("à mi-pente", proche(vues[15], 0.75), vues[15])
    _semaines(gs, 51)
    check("un lot gâté reste un an sur l'étagère (la suite : test_recolte_pourrie)",
          reserve.lots(gs, J) == [lot] and lot["etat"] == reserve.GATE)
    gs, lot = _garni("tomate")                       # garde 3
    frais = lot["nourrit"]
    A.secher(gs, J, lot["id"])
    _semaines(gs, 2)
    encore = lot["etat"]
    _semaines(gs, 1)
    check("sec au bout de trois semaines, il nourrit un peu moins", encore == reserve.QUI_SECHE
          and lot["etat"] == reserve.SECHE and proche(lot["nourrit"], 0.8 * frais))
    _semaines(gs, 39)
    tient = lot["etat"]
    _semaines(gs, 1)
    check("séché, il tient quarante semaines", (tient, lot["etat"])
          == (reserve.SECHE, reserve.GATE))


def test_manger():
    print("\n[2] manger")
    gs, lot = _garni("pommier")
    V.ensure_player(gs, J)["courante"] = 10.0
    _semaines(gs, 15)
    st, base = V.ensure_player(gs, J), lot["nourrit"] * 0.75 * (1 + lot["gout"])
    attendu = corps.manger(dict(st["corps"]), base)
    effort, faim = st["corps"]["effort"], st["corps"]["faim"]
    fait = A.manger_reserve(gs, J, lot["id"])
    check("une pièce, × fraîcheur, goût et faim", fait.refus is None and lot["nombre"] == 2
          and proche(fait.valeur, attendu) and proche(st["courante"], 10.0 + attendu), fait)
    check("gratuit, et le ventre se remplit", fait.effort == 0.0
          and st["corps"]["effort"] == effort and st["corps"]["faim"] < faim)
    A.manger_reserve(gs, J, lot["id"])
    A.manger_reserve(gs, J, lot["id"])
    check("la dernière mangée, le lot n'est plus là", reserve.lots(gs, J) == []
          and A.manger_reserve(gs, J, lot["id"]).refus == G.R_ABSENT)
    gs, lot = _garni("tomate")
    A.secher(gs, J, lot["id"])
    check("pas encore sec : refus", A.manger_reserve(gs, J, lot["id"]).refus == G.R_QUI_SECHE)
    _semaines(gs, 3)
    check("sec : il se mange", A.manger_reserve(gs, J, lot["id"]).valeur > 0)
    _semaines(gs, 40)
    n = lot["nombre"]
    check("gâté : refus, rien ne bouge", A.manger_reserve(gs, J, lot["id"]).refus == G.R_GATE
          and lot["nombre"] == n)
    gs, lot = _garni("tomate")
    lot["gout"], avant = -0.6, _vigueur(gs)
    fait = A.manger_reserve(gs, J, lot["id"])
    check("bouchée toxique : elle coûte, comme sur la plante",
          proche(fait.valeur, -gout.PERTE_TOXIQUE * A.HARVEST_GAIN_FULL * 0.6)
          and proche(_vigueur(gs), avant + fait.valeur))
    A.manger_reserve(gs, J, lot["id"])
    ev, = evenements(gs["log"])
    check("notée une fois, au pied d'origine", (ev.kind, ev.tile_id, ev.pos, ev.espece, ev.cause)
          == ("gout", "T0", (2, 3), "tomate", "toxique_fruit"), ev)


def test_secher():
    print("\n[3] sécher")
    refuses = set()
    for cle, f in FICHES.items():
        if f.organe != RIEN:
            gs, lot = _garni(cle)
            if A.secher(gs, J, lot["id"]).refus == G.R_PAS_SECHABLE:
                refuses.add(cle)
    check("ni noix, ni racines, ni grains", refuses == {
        "noyer", "noisetier", "chene", "hetre", "carotte", "ail", "ble", "seigle"}, refuses)
    gs, lot = _garni("basilic")
    A.secher(gs, J, lot["id"])
    check("deux fois : refus", A.secher(gs, J, lot["id"]).refus == G.R_QUI_SECHE)
    _semaines(gs, 3)
    check("déjà sec : refus", A.secher(gs, J, lot["id"]).refus == G.R_DEJA_SEC)
    gs, lot = _garni("basilic")
    _semaines(gs, 1)
    check("gâté : refus", A.secher(gs, J, lot["id"]).refus == G.R_GATE)


def test_graines():
    print("\n[4] graines")
    gs, lot = _garni("tomate")
    banque, modele = gs["player_seed_bank"], copy.deepcopy(lot["graines"])
    fait = A.extraire_graines(gs, J, lot["id"])
    check("deux graines, de cette lignée", fait.refus is None and lot["nombre"] == 2
          and banque.lots == {"tomate": modele} and len(modele) == 2)
    banque.lots["tomate"][0].genes["hauteur"] = 9.0
    check("la banque a ses copies", lot["graines"] == modele)
    bac, = gs["eco"]["T1"].structures
    check("la chair est au bac", proche(sum(x.masse for x in bac.contenu), lot["masse"]))
    for cle, attendu in (("figuier", G.R_STERILE), ("pommier", G.R_ARBRE),
                         ("basilic", G.R_PAS_UN_FRUIT), ("ble", G.R_PAS_UN_FRUIT)):
        gs, lot = _garni(cle)
        check(f"{cle} : refus", A.extraire_graines(gs, J, lot["id"]).refus == attendu
              and gs["player_seed_bank"].count() == 0)
    semables = set()
    for cle, f in FICHES.items():
        if f.organe != RIEN:
            gs, lot = _garni(cle)
            if G.refus(gs, lot, G.GRAINES) is None:
                semables.add(cle)
    check("quatre espèces à semer", semables
          == {"tomate", "courgette", "fraisier", "framboisier"}, semables)
    gs, lot = _garni("tomate", nombre=2, bacs=())
    A.extraire_graines(gs, J, lot["id"])
    A.extraire_graines(gs, J, lot["id"])
    chair, = reserve.lots(gs, J)
    check("sans bac : la chair attend, gâtée, sans graines", chair["etat"] == reserve.GATE
          and chair["nombre"] == 2 and chair["graines"] == []
          and gs["player_seed_bank"].count("tomate") == 4)
    check("on ne tire pas deux fois ses graines",
          A.extraire_graines(gs, J, chair["id"]).refus == G.R_GATE)


def test_compost():
    print("\n[5] compost")
    for cle, tissu in (("tomate", "fruit"), ("poivron", "fruit"), ("basilic", "herbace"),
                       ("carotte", "herbace")):
        gs, lot = _garni(cle, bacs=("T0", "T1"))
        _semaines(gs, 12)
        masse = lot["masse"] * lot["nombre"]
        fait = A.porter_au_compost(gs, J, lot["id"])
        premier, second = (gs["eco"][t].structures[0].contenu for t in ("T0", "T1"))
        check(f"{cle} : toute la masse au premier bac", fait.refus is None and masse > 0
              and reserve.lots(gs, J) == [] and [x.tissu for x in premier] == [tissu]
              and proche(premier[0].masse, masse) and not second)
    gs, lot = _garni("tomate", bacs=())
    check("sans bac : on le dit, le lot reste",
          A.porter_au_compost(gs, J, lot["id"]).refus == G.R_SANS_BAC
          and reserve.lots(gs, J) == [lot])


def test_prix():
    print("\n[6] prix et refus")
    for geste, agir in ((G.SECHER, A.secher), (G.GRAINES, A.extraire_graines),
                        (G.COMPOST, A.porter_au_compost)):
        gs, lot = _garni("tomate")
        st = V.ensure_player(gs, J)
        avant, travail = st["courante"], st["corps"]["effort"]
        fait = agir(gs, J, lot["id"])
        check(f"{geste} : l'effort annoncé, compté comme du travail", fait.effort > 0
              and proche(avant - st["courante"], fait.effort)
              and proche(st["corps"]["effort"] - travail, fait.effort))
        gs, lot = _garni("tomate")
        V.ensure_player(gs, J)["courante"], temoin = 0.1, copy.deepcopy(lot)
        check(f"{geste} : trop fatigué, refus sans dépense",
              agir(gs, J, lot["id"]).refus == G.R_FATIGUE and _vigueur(gs) == 0.1
              and reserve.lots(gs, J) == [temoin])
        check(f"{geste} : lot inconnu, refus", agir(gs, J, 99).refus == G.R_ABSENT
              and _vigueur(gs) == 0.1)


def test_carnet():
    print("\n[7] carnet")
    gs, lot = _garni("tomate")
    autre = {**lot, "nombre": 1, "semaine": ETE - 1}
    del autre["id"]
    autre = reserve.ajouter(gs, J, autre)
    lignes = _semaines(gs, 3)
    check("deux lots se gâtent, une seule note", autre["etat"] == lot["etat"] == reserve.GATE
          and [(e.kind, e.tile_id, e.pos, e.espece) for e in evenements(lignes)]
          == [(PERTE, "T0", (2, 3), "tomate")], lignes)

    srv = SimServer()
    with contextlib.redirect_stdout(sys.stderr):
        srv.cmd_init({"config": "smoke", "seed": 42})
    gs = srv.engine.game_state
    joueur = gs["current_player"]
    tile = gs["tiles"][0]
    tile.plants.clear()
    gs["eco"][tile.tile_id].structures.append(Structure(kind="bac", plot=(0, 0)))
    ensure_player_maitrise(gs, joueur)["objets"]["récolte"] = {"palier": 5, "preuves": 0}
    for cle in ("tomate", "courgette", "fraisier"):
        p = tile.add_plant(CATALOGUE[cle], 2, 2)
        p.fruits = [Fruit(0, 1.0, 0.05, 2)]
        A.recolter(gs, joueur, p, gs["eco"][tile.tile_id])
    tomate, courgette, fraise = reserve.lots(gs, joueur)
    A.extraire_graines(gs, joueur, courgette["id"])
    A.extraire_graines(gs, joueur, tomate["id"])
    A.secher(gs, joueur, tomate["id"])
    for _ in range(5):
        srv.cmd_step_week({})
    entrees = [e for e in gs["journal"][joueur]["entries"]
               if e["kind"] in (PERTE, SECHAGE_REUSSI, GRAINE_CHOISIE)]
    check("le vrai tick fait vivre la réserve", [fraise["etat"], tomate["etat"],
          courgette["etat"]] == [reserve.GATE, reserve.SECHE, reserve.GATE])
    check("trois premières fois au carnet, une seule fois chacune",
          sorted((e["kind"], e["espece"]) for e in entrees)
          == [(SECHAGE_REUSSI, "tomate"), (GRAINE_CHOISIE, "courgette"), (PERTE, "fraisier")],
          entrees)
    textes = [n["texte"] for n in carnet_lire(gs, joueur) if n["texte"].startswith("Pour la première")]
    check("elles se lisent, nom et lieu compris",
          len(textes) >= 3 and not any("{" in t or "None" in t for t in textes), textes)


def test_deterministe():
    print("\n[8] déterminisme")

    def passe():
        gs, lot = _garni("tomate", nombre=9)
        A.extraire_graines(gs, J, lot["id"])
        _semaines(gs, 2)
        A.manger_reserve(gs, J, lot["id"])
        A.secher(gs, J, lot["id"])
        _semaines(gs, 30)
        return reserve.lots(gs, J), gs["player_seed_bank"].lots, _vigueur(gs), gs["log"]
    check("deux passes identiques", passe() == passe())
    gs, _ = _garni("tomate")
    del gs["reserve"]
    Engine(gs).tick_semaine()
    check("sans réserve, le tick n'en crée pas", "reserve" not in gs)


def main() -> int:
    print("=== test_reserve ===")
    for t in (test_garde, test_manger, test_secher, test_graines, test_compost, test_prix,
              test_carnet, test_deterministe):
        t()
    rates = [n for n, ok in _results if not ok]
    print(f"\n{len(_results) - len(rates)}/{len(_results)} ok" + (f" — KO : {rates}" if rates else ""))
    return 1 if rates else 0


if __name__ == "__main__":
    sys.exit(main())
