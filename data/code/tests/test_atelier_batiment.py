"""
SYMBIOSE — tests/test_atelier_batiment.py
Sprint ATELIER BÂTI ① (D153 §4, G1-G7) : la lettre de Gaston, la pose, le chantier,
les plots couverts, le démontage, l'Atelier abri et lieu de construction.

Couvre (kickoff `sprints/joueur/outils/sprint_atelier_batiment/01_gaston_pose.md`) :
  1. Déclencheur `("outils", "premiere_casse")` : usage + casse/affûtage.
  2. Désir `perches_appentis` (comptées en masse) → marqueur `atelier_permis`.
  3. Pose : refus sans dépense (permis, place, ligneux, structure, perches,
     Vigueur), coûts payés, herbacées arrachées en litière.
  4. Chantier → bâti au bout de `SEMAINES_CHANTIER` semaines (vraie boucle).
  5. Masque : pas de levée, pas de semis, pas de pluie sous le toit.
  6. Abri et construction : ranger à l'Atelier bâti, emmancher là seulement.
  7. Démontage : bois rendu, sol tassé, masque retiré, outils à l'appentis.
  8. Pont : `poser_atelier` / `demonter_atelier`, `player.atelier`.

Usage (depuis data/code/) :
  python3 -m tests.test_atelier_batiment
"""
import contextlib
import copy
import sys

from fields.ecofields import Structure
from plants import PERENNIAL_CATALOGUE, PLANT_CATALOGUE
from sim import appentis as AP
from sim import atelier_batiment as AB
from sim import atelier_construire as AC
from sim import outils_objets as OO
from sim import outils_usure as OU
from sim import quetes as Q
from sim import vigueur as V
from sim.actions.deblocage import marquer_evenement
from sim.actions.gestes import planter
from sim.quetes_corpus import QUETES_CORPUS
from tools.simserver.server import SimServer

J = "joueur_1"
_results: list[tuple[str, bool]] = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {name}" + (f" — {detail}" if detail else ""))


def _srv(seed=42):
    srv = SimServer()
    with contextlib.redirect_stdout(sys.stderr):
        srv.cmd_init({"config": "full", "seed": seed})
    gs = srv.engine.game_state
    gs.setdefault("options", {}).setdefault(J, {})["vigueur_infinie"] = False
    V.ensure_player(gs, J)["courante"] = 100.0
    return srv, gs


def _perches(gs, n=AB.N_PERCHES):
    """Range `n` perches de charpente SÈCHES à l'appentis (un fagot de frêne)."""
    f = AP.garder_fagot(gs, J, "frene", n * AB.MASSE_PERCHE, 5.0, 250.0, True)
    f["sec"] = 1.0


def _site(gs, o=0):
    """Une tuile + un centre (tuile-local) où l'Atelier peut se poser, avec si
    possible une herbacée vivante dessous. Déterministe (ordre des tuiles)."""
    rows, cols = AB.dimensions(o)
    repli = None
    for t in gs["tiles"]:
        eco = gs["eco"][t.tile_id]
        for r0 in range(t.grid_rows - rows + 1):
            for c0 in range(t.grid_cols - cols + 1):
                plots = AB.plots_de(r0, c0, rows, cols)
                if AB._obstacle(gs, t, eco, plots) is not None:
                    continue
                x, y = (c0 + cols / 2) * 50.0, (r0 + rows / 2) * 50.0
                if any(p.is_alive and p.position in plots for p in t.plants):
                    return t, eco, x, y, plots
                repli = repli or (t, eco, x, y, plots)
    return repli


def test_declencheur():
    print("\n[1] déclencheur : première casse après usage")
    _, gs = _srv()
    lettre = QUETES_CORPUS["lettre_atelier_gaston"]
    check("au départ : rien", not Q._declencheur_satisfait(gs, J, lettre.declencheur))
    OO.saisir(gs, J, "secateur")
    for _ in range(OU.USAGE_MIN):
        OU.user_au_geste(gs, J, "couper")
    check("usage seul : pas encore", not OU.premiere_casse(gs, J))
    obj = OO.objets(gs, J)["secateur"]
    OO.ranger(gs, J, "secateur")
    obj["pieces"]["lame"] = 0.4
    OU.affuter(gs, J, "secateur")
    check("usage + lame affûtée : Gaston écrit",
          Q._declencheur_satisfait(gs, J, lettre.declencheur))
    _, gs2 = _srv()
    OO.saisir(gs2, J, "beche")
    gs2["outils_histoire"] = {J: {"gestes": OU.USAGE_MIN, "casse": False, "affute": False}}
    OO.objets(gs2, J)["beche"]["pieces"]["manche"] = 0.0
    check("usage + manche cassé : Gaston écrit", OU.premiere_casse(gs2, J))
    check("la lettre ne nomme pas le geste (ni « poser » ni « construire »)",
          not any(m in lettre.texte_lettre.lower() for m in ("poser", "pose ", "construi")))
    check("le corpus et le moteur disent le même nombre de perches",
          lettre.condition == ("perches_appentis", AB.N_PERCHES))


def test_desir():
    print("\n[2] désir : des perches sèches → Gaston vient aider")
    _, gs = _srv()
    Q.ajouter_quete(gs, QUETES_CORPUS["lettre_atelier_gaston"])
    Q.evaluer_etat(gs)
    check("sans perches : quête ouverte", not Q.est_accomplie(gs, "lettre_atelier_gaston"))
    f = AP.garder_fagot(gs, J, "frene", AB.N_PERCHES * AB.MASSE_PERCHE, 5.0, 250.0, True)
    Q.evaluer_etat(gs)
    check("perches encore vertes : pas comblé", not Q.est_accomplie(gs, "lettre_atelier_gaston"))
    f["sec"] = 1.0
    phrase = Q.avancement(gs, "lettre_atelier_gaston")
    check("avancement en mots, sans chiffre", not any(ch.isdigit() for ch in phrase), phrase)
    Q.evaluer_etat(gs)
    Q.remettre_recompenses(gs, J)
    check("désir comblé → `atelier_permis`", AB.est_permis(gs, J))


def test_pose():
    print("\n[3] pose : refus sans dépense, puis coûts payés")
    _, gs = _srv()
    t, eco, x, y, plots = _site(gs)
    courante = lambda: V.ensure_player(gs, J)["courante"]
    ok, msg = AB.poser_atelier(gs, J, t, eco, x, y, 0)
    check("sans permis : refus", not ok and courante() == 100.0, msg)
    marquer_evenement(gs, J, AB.MARQUEUR_PERMIS)
    ok, msg = AB.poser_atelier(gs, J, t, eco, 1.0, 1.0, 0)
    check("débord de tuile : refus", not ok and courante() == 100.0, msg)
    ok, msg = AB.poser_atelier(gs, J, t, eco, x, y, 0)
    check("sans perches : refus", not ok and courante() == 100.0, msg)
    _perches(gs)
    r, c = sorted(plots)[0]
    arbre = t.add_plant(PERENNIAL_CATALOGUE["pommier"], r, c)
    ok, msg = AB.poser_atelier(gs, J, t, eco, x, y, 0)
    check("un ligneux sous l'emprise : refus", not ok and courante() == 100.0, msg)
    t.plants.remove(arbre)
    eco.structures.append(Structure(kind="bac", plot=(r, c)))
    ok, msg = AB.poser_atelier(gs, J, t, eco, x, y, 0)
    check("une structure sous l'emprise : refus", not ok and courante() == 100.0, msg)
    eco.structures.pop()
    V.ensure_player(gs, J)["courante"] = AB.COUT_ATELIER - 1.0
    ok, msg = AB.poser_atelier(gs, J, t, eco, x, y, 0)
    check("trop las : refus, Vigueur intacte",
          not ok and courante() == AB.COUT_ATELIER - 1.0, msg)
    V.ensure_player(gs, J)["courante"] = 100.0
    herbes = [p for p in t.plants if p.is_alive and p.position in plots]
    ok, msg = AB.poser_atelier(gs, J, t, eco, x, y, 0)
    check("pose : chantier ouvert", ok and AB.lire(gs, J)["etat"] == "chantier", msg)
    check("Vigueur payée en entier", courante() == 100.0 - AB.COUT_ATELIER)
    check("perches consommées", AB.perches_disponibles(gs, J) == 0)
    check("herbacées arrachées (couchées en litière)",
          all(not p.is_alive and p.stade_mort == "couchee" for p in herbes), len(herbes))
    check("plots couverts = emprise 6×4", t.plots_couverts == plots and len(plots) == 24)
    ok, msg = AB.poser_atelier(gs, J, t, eco, x, y, 0)
    check("un seul Atelier", not ok, msg)


def test_chantier_et_masque():
    print("\n[4-5] chantier (vraie boucle) et masque")
    srv, gs = _srv()
    gs["options"][J]["vigueur_infinie"] = True
    marquer_evenement(gs, J, AB.MARQUEUR_PERMIS)
    _perches(gs)
    t, eco, x, y, plots = _site(gs, o=1)
    ok, _ = AB.poser_atelier(gs, J, t, eco, x, y, 1)
    check("orientation 1 : emprise nord-sud (6 lignes × 4 colonnes)",
          ok and len({r for r, _ in plots}) == 6 and len({c for _, c in plots}) == 4)
    r, c = sorted(plots)[5]
    check("rien ne lève sous le toit", t.add_plant(PLANT_CATALOGUE["tomate"], r, c) is None)
    bank = gs.get("player_seed_bank")
    if bank is not None:
        from sim.seeds import Seed
        bank.add(Seed(species="tomate"))
        avant = sum(len(v) for v in t.grains_en_attente.values())
        check("planter refusé sous le toit",
              not planter(gs, J, t, eco, "tomate", r, c)
              and sum(len(v) for v in t.grains_en_attente.values()) == avant)
    e1, e2 = copy.deepcopy(eco), copy.deepcopy(eco)
    for e in (e1, e2):
        e.humidite.set(r, c, 0.5)
    e1.tick_hydrology(t.soil_type, pluie_event=0.3)
    e2.tick_hydrology(t.soil_type, pluie_event=0.3, plots_secs=t.plots_couverts)
    check("pas de pluie sous le toit", e2.humidite.at_plot(r, c) < e1.humidite.at_plot(r, c))
    r2, c2 = next((i, j) for i in range(t.grid_rows) for j in range(t.grid_cols)
                  if (i, j) not in plots)
    check("dehors, la pluie inchangée", e1.humidite.at_plot(r2, c2) == e2.humidite.at_plot(r2, c2))
    etats = []
    with contextlib.redirect_stdout(sys.stderr):
        for _ in range(AB.SEMAINES_CHANTIER):
            etats.append(AB.lire(gs, J)["etat"])
            srv.cmd_step_week({})
    check("en chantier pendant les semaines de travaux",
          etats == ["chantier"] * AB.SEMAINES_CHANTIER, etats)
    check("chantier fini au bout de SEMAINES_CHANTIER semaines",
          AB.lire(gs, J)["etat"] == "bati")
    check("le masque survit aux ticks", t.plots_couverts == plots)


def test_abri_construction_demontage():
    print("\n[6-7] abri, construction, démontage")
    srv, gs = _srv()
    gs["options"][J]["vigueur_infinie"] = True
    marquer_evenement(gs, J, AB.MARQUEUR_PERMIS)
    _perches(gs)
    t, eco, x, y, plots = _site(gs)
    AB.poser_atelier(gs, J, t, eco, x, y, 0)
    AP.garder_fagot(gs, J, "noisetier", 3.0, 2.0, 160.0, True)
    ok, msg = AC.construire(gs, J, "tuteurs")
    check("chantier : on ne construit pas encore", not ok and "atelier" in msg, msg)
    AB.lire(gs, J)["etat"] = "bati"
    OO.saisir(gs, J, "beche")
    # ABRI DE JARDIN ① (D185) : le défaut est l'abri ; l'Atelier se CHOISIT.
    ok, msg = OO.ranger(gs, J, "beche", lieu="atelier")
    check("ranger → à l'Atelier bâti", ok and OO.objets(gs, J)["beche"]["lieu"] == "atelier", msg)
    ok, msg = AC.construire(gs, J, "tuteurs")
    check("Atelier bâti : on construit", ok, msg)
    beche = OO.objets(gs, J)["beche"]
    beche["pieces"]["manche"] = 0.0
    f = AP.garder_fagot(gs, J, "frene", 2.0, 3.2, 120.0, True)
    f["sec"] = 1.0
    beche.update(lieu="appentis", retour="appentis")
    ok, msg = AC.construire(gs, J, "manche", outil="beche")
    check("emmancher : outil à l'appentis refusé", not ok and "atelier" in msg, msg)
    beche.update(lieu="atelier", retour="atelier")
    OO.livrer(gs, J, "etau", "atelier")   # INTÉRIEUR ATELIER ① (D185) : étau requis
    ok, msg = AC.construire(gs, J, "manche", outil="beche")
    check("emmancher : outil à l'Atelier", ok and beche["pieces"]["manche"] == 1.0, msg)
    secateur = OO.objets(gs, J)["secateur"]
    secateur.update(lieu="atelier", retour="atelier")
    secateur["pieces"]["lame"] = 0.3
    OO.objets(gs, J)["pierre"].update(lieu="atelier", retour="atelier")   # ABRI ① : pierre au même lieu
    ok, _ = OU.affuter(gs, J, "secateur")
    check("affûter à l'Atelier", ok and secateur["pieces"]["lame"] == 1.0)
    check("l'Atelier est un abri (pas de rouille)", "atelier" in OU.ABRIS)

    print("  — démontage")
    sol = gs["eco"][t.tile_id].structure_sol
    r, c = sorted(plots)[0]
    s_avant = sol.at_plot(r, c)
    bm_avant = AP.lire(gs, J)["bois_mele"]["masse"]
    masse = AB.lire(gs, J)["masse_bois"]
    ok, msg = AB.demonter_atelier(gs, J)
    check("démonté", ok and AB.lire(gs, J) is None, msg)
    check("la moitié du bois revient en bois mêlé",
          abs(AP.lire(gs, J)["bois_mele"]["masse"] - bm_avant - masse * AB.PART_BOIS_RECUP) < 1e-6)
    check("plots libérés", not (t.plots_couverts & plots))
    check("sol tassé sous l'ancienne emprise",
          abs(sol.at_plot(r, c) - s_avant * (1 - AB.TASSEMENT)) < 1e-9)
    check("outils de l'Atelier → appentis",
          all(o["lieu"] != "atelier" for o in OO.objets(gs, J).values()))
    check("une plante peut de nouveau lever", t.add_plant(PLANT_CATALOGUE["tomate"], r, c) is not None)
    ok, _ = AB.demonter_atelier(gs, J)
    check("rien à démonter : refus", not ok)


def test_pont():
    print("\n[8] pont")
    srv, gs = _srv()
    gs["options"][J]["vigueur_infinie"] = True
    snap = srv.cmd_snapshot({})["snapshot"]["player"]["atelier"]
    check("player.atelier : ni permis ni perches au départ",
          snap == {"permis": False, "perches": False}, snap)
    marquer_evenement(gs, J, AB.MARQUEUR_PERMIS)
    _perches(gs)
    t, _, x, y, plots = _site(gs, o=2)
    rep = srv.cmd_poser_atelier({"tile": t.tile_id, "x_cm": x, "y_cm": y, "orientation": 2})
    at = rep["snapshot"]["player"]["atelier"]
    check("poser_atelier appliqué", rep["ok"] and rep["result"]["applied"], rep["result"]["message"])
    r0 = min(r for r, _ in plots)
    c0 = min(c for _, c in plots)
    check("bloc : face nord, chantier, rect MONDE 300×200",
          at["face"] == "nord" and at["etat"] == "chantier"
          and at["rect"]["x0_cm"] == t.origin_x_cm + c0 * 50
          and at["rect"]["y0_cm"] == t.origin_y_cm + r0 * 50
          and at["rect"]["x1_cm"] - at["rect"]["x0_cm"] == 300
          and at["rect"]["y1_cm"] - at["rect"]["y0_cm"] == 200, at)
    bad = srv.cmd_poser_atelier({"tile": "zorglub", "x_cm": 1, "y_cm": 1})
    check("tuile inconnue : erreur de protocole", not bad["ok"])
    rep = srv.cmd_demonter_atelier({})
    check("demonter_atelier appliqué", rep["result"]["applied"]
          and "rect" not in rep["snapshot"]["player"]["atelier"])


def test_opt_in():
    print("\n[9] opt-in : rien sans pose")
    _, gs = _srv()
    check("aucune clé `atelier` sans pose", "atelier" not in gs)
    check("aucun plot couvert", all(not t.plots_couverts for t in gs["tiles"]))


if __name__ == "__main__":
    for fn in (test_declencheur, test_desir, test_pose, test_chantier_et_masque,
               test_abri_construction_demontage, test_pont, test_opt_in):
        fn()
    ok = sum(1 for _, r in _results if r)
    print(f"\n{'=' * 60}\nRÉSULTAT : {ok}/{len(_results)} vérifications passées\n{'=' * 60}")
    sys.exit(0 if ok == len(_results) else 1)
