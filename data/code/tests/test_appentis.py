"""
SYMBIOSE — tests/test_appentis.py
Sprint OUTILS INCARNÉS ③ (D149) : appentis, bois tracé, Atelier qui construit,
lettre de vannerie.

Couvre (kickoff `sprints/joueur/outils/sprint_outils_incarnes/03_appentis_atelier.md`) :
  1. Fagot gardé : la masse qui va au fagot ne va PAS en litière (deux mondes
     jumeaux, l'un garde, l'autre laisse) ; bois laissé = comportement inchangé.
  2. Herbacée : `garder_bois` sans effet (litière comme avant).
  3. Lisière recépée et gardée : fagot droit de l'essence du secteur, rien au sol.
  4. Glaner le bois mort → bois mêlé (brassée, double avec un panier) ; monde sans
     appentis : le bois reste au sol.
  5. Séchage hebdo (vert → sec en ~8 semaines).
  6. Recettes : manche (hérite des qualités, bois vert plus fragile), panier (savoir +
     osier), tuteurs (porte palissage) ; refus sans Vigueur.
  7. Lettre de vannerie : arrive quand l'osier est à l'appentis.
  8. Pont : `player.appentis` en mots, commande `construire`, `garder_bois` en params.

Usage (depuis data/code/) :
  python3 -m tests.test_appentis
"""
import contextlib
import sys

from plants import PERENNIAL_CATALOGUE
from sim import actions as A
from sim import appentis as AP
from sim import atelier_construire as AC
from sim import maitrise, quetes as Q
from sim import vigueur as V
from sim.actions.deblocage import marquer_evenement, condition_remplie
from sim.bois_qualites import qualites
from tools.simserver.server import SimServer

J = "joueur_1"
_results: list[tuple[str, bool]] = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    flag = "✅" if cond else "❌"
    print(f"  {flag} {name}" + (f" — {detail}" if detail else ""))


def _srv(seed=42):
    srv = SimServer()
    with contextlib.redirect_stdout(sys.stderr):
        srv.cmd_init({"config": "full", "seed": seed})
    gs = srv.engine.game_state
    gs.setdefault("options", {}).setdefault(J, {})["vigueur_infinie"] = True
    return srv


def _bois_sol(gs) -> float:
    return sum(p.masse for eco in gs["eco"].values() for row in eco.litiere
               for cell in row for p in cell if p.tissu == "bois")


def _plante(gs, especes):
    """(tuile, plante) : première plante vivante d'une des `especes`, en ordre stable."""
    for t in sorted(gs["tiles"], key=lambda t: t.tile_id):
        for p in t.plants:
            if p.is_alive and p.plant_class in especes and len(p.segments) > 3:
                return t, p
    return None, None


def test_fagot_garde():
    print("\n[1] fagot gardé = masse retirée de la litière")
    ligneux = set(PERENNIAL_CATALOGUE.values())
    res = {}
    for garder in (False, True):
        srv = _srv()
        gs = srv.engine.game_state
        t, p = _plante(gs, ligneux)
        eco = gs["eco"][t.tile_id]
        avant = _bois_sol(gs)
        ok = A.tailler(gs, J, p, eco, cible="branche", garder_bois=garder)
        ap = AP.lire(gs, J)
        res[garder] = (ok, _bois_sol(gs) - avant,
                       sum(f["masse"] for f in ap["fagots"]), ap["fagots"], p.name)
    (ok0, sol0, fag0, _, nom), (ok1, sol1, fag1, fagots, _) = res[False], res[True]
    check("laisser : le bois tombe en litière, aucun fagot", ok0 and sol0 > 0 and fag0 == 0,
          (nom, sol0))
    check("garder : rien en litière", ok1 and abs(sol1) < 1e-9, sol1)
    check("garder : le fagot porte exactement la masse laissée ailleurs",
          abs(fag1 - sol0) < 1e-6, (fag1, sol0))
    f = fagots[0]
    check("le fagot est tracé (espèce, diam, longueur, droit, vert)",
          f["espece"] in PERENNIAL_CATALOGUE and f["diam_cm"] > 0 and f["longueur_cm"] > 0
          and isinstance(f["droit"], bool) and f["sec"] == 0.0, f)


def test_herbacee():
    print("\n[2] herbacée : garder_bois sans effet")
    srv = _srv()
    gs = srv.engine.game_state
    ligneux = set(PERENNIAL_CATALOGUE.values())
    herb = {p.plant_class for t in gs["tiles"] for p in t.plants
            if p.is_alive and p.plant_class not in ligneux
            and not p.plant_class.sans_squelette() and len(p.segments) > 3}
    t, p = _plante(gs, herb)
    if p is None:
        check("une herbacée à squelette existe dans le monde full", False)
        return
    eco = gs["eco"][t.tile_id]
    A.tailler(gs, J, p, eco, cible="branche", garder_bois=True)
    check("aucun fagot pour une herbacée", not AP.lire(gs, J)["fagots"], p.name)


def test_lisiere():
    print("\n[3] recépage de lisière gardé")
    srv = _srv(seed=1)                       # seed 1 : saule à l'ouest (côté 3)
    gs = srv.engine.game_state
    gs["gestes_debloques"][J] |= {"receper", "abattre"}
    s = next(s for s in gs["ceinture"] if s["cote"] == 3)
    avant = _bois_sol(gs)
    ok = A.receper(gs, J, 3, garder_bois=True)
    f = AP.lire(gs, J)["fagots"]
    check("recépé, rien au sol", ok and abs(_bois_sol(gs) - avant) < 1e-9)
    check("fagot droit de l'essence du secteur (saule), gros bois mûr",
          f and f[0]["espece"] == s["essence"] == "saule" and f[0]["droit"]
          and f[0]["masse"] > 0 and f[0]["diam_cm"] == A.paysage.BOIS_COUPE_DIAM_CM, f)
    # Le taillis recoupé un an après donne des rejets fins : de l'osier.
    s["annees_depuis_coupe"] = 1.0
    s["hauteur_canopee"] = 150.0
    A.receper(gs, J, 3, garder_bois=True)
    check("taillis d'un an recépé → osier", AP.masse_osier(gs, J) > 0,
          AP.lire(gs, J)["fagots"])
    # Friche sans essence (seed 42) : bois de lisière mêlé.
    srv = _srv()
    gs = srv.engine.game_state
    gs["gestes_debloques"][J] |= {"abattre"}
    next(s for s in gs["ceinture"] if s["cote"] == 3)["hauteur_canopee"] = 200.0   # friche haute
    A.abattre(gs, J, 3, garder_bois=True)
    f = AP.lire(gs, J)["fagots"]
    check("friche abattue → fagot mêlé (espèce inconnue), tordu",
          f and f[0]["espece"] is None and not f[0]["droit"], f)


def test_glaner():
    print("\n[4] glaner le bois mort")
    srv = _srv()
    gs = srv.engine.game_state
    eco = gs["eco"][gs["tiles"][0].tile_id]
    eco.litiere[3][3] = []
    eco.deposer_litiere(3, 3, "bois", 5.0, 3.0)
    eco.litiere[3][3][0].age_sem = 52.0
    pris = A.glaner(gs, J, eco, 3, 3)
    bm = AP.lire(gs, J)["bois_mele"]
    reste = sum(p.masse for p in eco.litiere[3][3] if p.tissu == "bois")
    check("une brassée ramassée, masse conservée",
          abs(pris - A.paillage.BRASSEE_BOIS) < 1e-9 and abs(reste + bm["masse"] - 5.0) < 1e-9,
          (pris, reste, bm))
    check("bois mêlé vieilli (solidité < 1)", 0 < bm["solidite"] < 1, bm)
    AP.etat(gs, J)["paniers"] = 1
    pris2 = A.glaner(gs, J, eco, 3, 3)
    check("avec un panier : double brassée", abs(pris2 - 2 * A.paillage.BRASSEE_BOIS) < 1e-9,
          pris2)
    # Monde sans appentis (tests de façade, smoke) : comportement d'avant.
    gs2 = {"seed": 1}
    V.ensure_player(gs2, J)
    check("sans appentis : bois seul → rien à glaner", A.glaner(gs2, J, eco, 3, 3) == 0.0)


def test_sechage():
    print("\n[5] séchage")
    gs = {}
    AP.garder_fagot(gs, J, "noisetier", 1.0, 3.0, 100.0, True)
    for _ in range(4):
        AP.tick_sechage(gs)
    f = AP.lire(gs, J)["fagots"][0]
    check("à mi-chemin après 4 semaines", abs(f["sec"] - 0.5) < 1e-9, f["sec"])
    for _ in range(10):
        AP.tick_sechage(gs)
    check("sec (borné à 1) après 8+ semaines", f["sec"] == 1.0)


def test_recettes():
    print("\n[6] recettes de l'Atelier")
    srv = _srv()
    gs = srv.engine.game_state
    gs["options"][J]["vigueur_infinie"] = False
    V.ensure_player(gs, J)["courante"] = 100.0
    beche = gs["outils_objets"][J]["beche"]
    beche.update(lieu="appentis", x_cm=None, y_cm=None)
    beche["pieces"]["manche"] = 0.0
    # APPENTIS VISIBLE ① (D153 §3 AP3) : en monde de jeu, on ne construit rien à
    # l'appentis. Puis DISPENSE de banc : sans appentis-lieu, l'Atelier abstrait.
    AP.garder_fagot(gs, J, "frene", 2.0, 3.2, 120.0, True)
    ok, msg = AC.construire(gs, J, "manche", outil="beche")
    check("monde de jeu : construire à l'appentis refusé, sans Vigueur",
          not ok and "atelier" in msg and V.ensure_player(gs, J)["courante"] == 100.0, msg)
    gs.pop("appentis_lieu")
    AP.retirer(gs, J, AP.lire(gs, J)["fagots"][-1], 2.0)
    AP.garder_fagot(gs, J, "chene", 2.0, 3.0, 60.0, True)            # trop court
    ok, _ = AC.construire(gs, J, "manche", outil="beche")
    check("manche : matière insuffisante → refus sans Vigueur",
          not ok and V.ensure_player(gs, J)["courante"] == 100.0)
    AP.garder_fagot(gs, J, "frene", 2.0, 3.2, 120.0, True)
    ok, msg = AC.construire(gs, J, "manche", outil="beche")
    q = qualites("frene")
    check("manche refait : pièce neuve", ok and beche["pieces"]["manche"] == 1.0, msg)
    check("hérite des qualités du frêne, vert → chocs × 0,5",
          beche["bois"]["densite"] == q["densite"]
          and abs(beche["bois"]["chocs"] - q["chocs"] * 0.5) < 1e-9, beche["bois"])
    check("coût Vigueur débité", V.ensure_player(gs, J)["courante"] == 100.0 - AC.COUT["manche"])
    # Panier : savoir puis osier.
    AP.garder_fagot(gs, J, "saule", 4.0, 1.0, 120.0, True)
    ok, _ = AC.construire(gs, J, "panier")
    check("panier sans la lettre : refus", not ok)
    marquer_evenement(gs, J, "lettre_vannerie")
    ok, msg = AC.construire(gs, J, "panier")
    check("panier tressé, vannerie découverte",
          ok and AP.lire(gs, J)["paniers"] == 1
          and maitrise.palier(gs, J, "vannerie") >= 1, msg)
    check("osier consommé", abs(AP.masse_osier(gs, J) - 1.0) < 1e-9, AP.masse_osier(gs, J))
    # Tuteurs : brins droits et fins → porte palissage.
    AP.garder_fagot(gs, J, "noisetier", 3.0, 2.0, 160.0, True)
    ok, msg = AC.construire(gs, J, "tuteurs")
    check("tuteurs appointés → posseder_tuteurs",
          ok and condition_remplie(gs, J, ("action", "posseder_tuteurs")), msg)
    check("palissage découvert par sa porte", maitrise.palier(gs, J, "palissage") >= 1)


def test_lettre():
    print("\n[7] lettre de vannerie")
    gs = {"week": 1}
    decl = ("appentis", "osier")
    check("pas d'osier : la lettre n'arrive pas", not Q._declencheur_satisfait(gs, J, decl))
    AP.garder_fagot(gs, J, "saule", 1.0, 1.0, 100.0, True)
    check("osier à l'appentis : la lettre arrive", Q._declencheur_satisfait(gs, J, decl))
    from sim.quetes_corpus import QUETES_CORPUS
    q = QUETES_CORPUS["lettre_vannerie_gaston"]
    check("grammaire (technique, vannerie, lettre_vannerie), donneur Gaston",
          q.recompense == ("technique", "vannerie", "lettre_vannerie")
          and q.donneur == "Gaston" and q.declencheur == decl)


def test_pont():
    print("\n[8] pont 0.6.32")
    srv = _srv()
    gs = srv.engine.game_state
    t, p = _plante(gs, set(PERENNIAL_CATALOGUE.values()))
    gs["outils_objets"][J]["secateur"].update(lieu="main")
    r = srv.cmd_action({"verb": "tailler", "target": {"tile": t.tile_id, "x_cm": p.x_cm,
                        "y_cm": p.y_cm}, "params": {"cible": "branche", "garder_bois": True}})
    check("tailler + garder_bois par le pont", r["result"]["applied"], r["result"])
    ap = srv.cmd_snapshot({})["snapshot"]["player"]["appentis"]
    check("player.appentis en mots", ap and ap["fagots"]
          and ap["fagots"][0]["texte"].startswith(("fagot", "osier")), ap)
    check("aucun chiffre dans les textes",
          not any(ch.isdigit() for f in ap["fagots"] for ch in f["texte"]))
    r = srv.cmd_construire({"recette": "potence"})
    check("recette inconnue → erreur de protocole", not r["ok"])
    r = srv.cmd_construire({"recette": "tuteurs"})
    check("construire répond {result, snapshot}", r["ok"] and "applied" in r["result"]
          and "snapshot" in r)


def test_determinisme():
    print("\n[9] déterminisme")
    out = []
    for _ in range(2):
        srv = _srv()
        gs = srv.engine.game_state
        t, p = _plante(gs, set(PERENNIAL_CATALOGUE.values()))
        A.tailler(gs, J, p, gs["eco"][t.tile_id], cible="branche", garder_bois=True)
        out.append(repr(AP.lire(gs, J)))
    check("deux runs identiques", out[0] == out[1])


if __name__ == "__main__":
    for fn in (test_fagot_garde, test_herbacee, test_lisiere, test_glaner, test_sechage,
               test_recettes, test_lettre, test_pont, test_determinisme):
        fn()
    ok = sum(1 for _, r in _results if r)
    print(f"\n{'=' * 60}\nRÉSULTAT : {ok}/{len(_results)} vérifications passées\n{'=' * 60}")
    sys.exit(0 if ok == len(_results) else 1)
