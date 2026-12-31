"""
SYMBIOSE — tests/test_reserve_pont.py
RÉCOLTE GARDÉE ④ (D137, pont 0.6.71) : ce que la vue lit de la réserve et peut lui demander.

  1. `player.reserve` : un contenant par espèce et par état, en mots, dans un ordre stable.
  2. Commande `reserve` : une pièce ou tout le contenant, prix, refus sans dépense, erreurs.
  3. Brins : `brins_pris` sur la plante (complet et delta), repousse, table des places.
  4. Le banc F5 `recolte_gardee` a de quoi exercer chaque geste, par le vrai sous-process.

Lancement (depuis data/code) :  python3 -m tests.test_reserve_pont
"""
import json
import re
import sys

from plants import PERENNIAL_CATALOGUE, PLANT_CATALOGUE
from sim import reserve, vigueur as V
from sim.actions import reserve_gestes as G
from sim.actions.taille_herbacee import semaines_rabattu
from sim.recolte_fiches import BRIN, FICHES, RIEN
from tests.simserver.harness import ServerProc
from tools.simserver.recolte_pont import niveau_de, pieces_en_mots
from tools.simserver.server import SimServer

CATALOGUE = {**PLANT_CATALOGUE, **PERENNIAL_CATALOGUE}
CLES = {"id", "espece", "organe", "etat", "niveau", "texte", "verbes", "refus"}
_results: list[tuple[str, bool]] = []


def check(nom, cond, detail=""):
    _results.append((nom, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {nom}" + (f" — {detail}" if detail else ""))


def _banc():
    srv = SimServer()
    assert srv.cmd_init({"config": "recolte_gardee"})["ok"]
    gs = srv.engine.game_state
    return srv, gs, gs["current_player"]


def _joueur(srv):
    return srv.cmd_snapshot({})["snapshot"]["player"]


def _caisse(srv, espece, etat):
    return next((c for c in _joueur(srv)["reserve"]
                 if (c["espece"], c["etat"]) == (espece, etat)), None)


def _lot(gs, j, espece="pommier", etat=reserve.FRAIS, depuis=None, nombre=3, pied=0.0):
    depuis = gs["week"] if depuis is None else depuis
    return reserve.ajouter(gs, j, {
        "espece": espece, "organe": FICHES[espece].organe, "etat": etat,
        "pied": ("RECOLTE", pied, 0.0), "semaine": depuis, "depuis": depuis, "nombre": nombre,
        "nourrit": 0.4, "gout": 1.0, "masse": 0.02, "graines": []})


def test_bloc():
    print("\n[1] les contenants")
    srv, gs, j = _banc()
    bloc = _joueur(srv)["reserve"]
    check("cinq contenants, toutes les clés",
          len(bloc) == 5 and all(set(c) == CLES for c in bloc), [c["texte"] for c in bloc])
    check("aucun chiffre dans les mots",
          not any(re.search(r"\d", c["texte"] + "".join(c["refus"].values())) for c in bloc))
    check("verbes et refus se partagent les quatre gestes",
          all(sorted([*c["verbes"], *c["refus"]]) == sorted(G.EFFORT) for c in bloc))
    check("la pomme dit pourquoi on ne la sème pas",
          _caisse(srv, "AppleTree", "frais")["refus"] == {"graines": G.R_ARBRE})
    check("le gâté ne va qu'au compost", _caisse(srv, "CherryTree", "gate")["verbes"] == ["compost"])

    reserve.etat(gs, j)["lots"].clear()
    semaine = gs["week"]
    vieux = _lot(gs, j, depuis=semaine - 8, pied=1.0)
    _lot(gs, j, depuis=semaine - 2, pied=2.0)
    jeune = _lot(gs, j, pied=3.0, nombre=1)
    check("trois pieds, un seul contenant, le plus pressé désigné",
          [(c["id"], c["etat"], c["niveau"]) for c in _joueur(srv)["reserve"]]
          == [(vieux["id"], "frais", "moyen")], _joueur(srv)["reserve"])
    vieux["depuis"] = semaine - 15                       # passé la moitié d'une garde de 20
    bloc = _joueur(srv)["reserve"]
    check("un lot qui fatigue passe en « avancé », à côté",
          [c["etat"] for c in bloc] == ["frais", "avance"] and bloc[1]["id"] == vieux["id"])
    check("la réserve du moteur garde ses trois lots", len(reserve.lots(gs, j)) == 3)
    check("une seule pièce se dit au singulier", pieces_en_mots("pommier", jeune["nombre"]) == "une pomme")
    check("niveaux : peu, moyen, plein",
          [niveau_de(n) for n in (1, 6, 7, 15, 16, 900)]
          == ["peu", "peu", "moyen", "moyen", "plein", "plein"])
    voyelles = [f.plusieurs for f in FICHES.values() if f.plusieurs[:1] in tuple("aeéèêiouyh")]
    check("aucun pluriel n'appelle une élision (« dizaine de… »)", not voyelles, voyelles)

    neuf = SimServer()
    neuf.cmd_init({"config": "smoke"})
    check("sans récolte : liste vide, et lire ne crée rien",
          _joueur(neuf)["reserve"] == [] and reserve.CLE not in neuf.engine.game_state)


def test_commande():
    print("\n[2] la commande `reserve`")
    srv, gs, j = _banc()
    solde = lambda: V.ensure_player(gs, j)["courante"]

    def jouer(verbe, espece, etat="frais"):
        return srv.cmd_reserve({"verbe": verbe, "lot": _caisse(srv, espece, etat)["id"]})["result"]

    V.ensure_player(gs, j)["courante"] = 50.0
    r = jouer("manger", "AppleTree")
    check("manger : une pomme de moins, la force revient",
          r["applied"] and solde() > 50.0 and sum(
              l["nombre"] for l in reserve.lots(gs, j) if l["espece"] == "pommier") == 19, r["message"])
    avant, banque = solde(), gs["player_seed_bank"].count("tomate")
    r = jouer("graines", "Tomato")
    check("graines : à la banque, la chair au compost, le geste payé",
          r["applied"] and gs["player_seed_bank"].count("tomate") == banque + 2
          and "au compost" in r["message"] and proche(solde(), avant - G.EFFORT["graines"]), r["message"])

    for k in range(3):                                   # trois pieds de plus, même caisse
        _lot(gs, j, depuis=gs["week"], pied=float(k))
    avant = solde()
    r = jouer("secher", "AppleTree")
    check("sécher : toute la caisse, un prix par lot",
          r["applied"] and proche(solde(), avant - 4 * G.EFFORT["secher"])
          and _caisse(srv, "AppleTree", "frais") is None
          and _caisse(srv, "AppleTree", "qui_seche")["niveau"] == "plein", r["message"])

    for k in range(3):
        _lot(gs, j, "cerisier", reserve.GATE, pied=float(k))
    V.ensure_player(gs, j)["courante"] = 2.5 * G.EFFORT["compost"]
    r = jouer("compost", "CherryTree", "gate")
    reste = [l for l in reserve.lots(gs, j) if l["espece"] == "cerisier"]
    check("compost, trop peu de force : on jette ce qu'on peut, et on le dit",
          r["applied"] and len(reste) == 2 and G.R_FATIGUE in r["message"], r["message"])
    V.ensure_player(gs, j)["courante"] = 0.0
    r = jouer("compost", "CherryTree", "gate")
    check("à bout de force : refus en mots, rien ne bouge",
          not r["applied"] and r["message"] == G.R_FATIGUE
          and len([l for l in reserve.lots(gs, j) if l["espece"] == "cerisier"]) == 2)
    V.ensure_player(gs, j)["courante"] = 50.0
    r = jouer("manger", "CherryTree", "gate")
    check("manger du gâté : refus sans dépense", not r["applied"] and solde() == 50.0, r["message"])

    gs["eco"]["RECOLTE"].structures.clear()
    r = jouer("graines", "Tomato")
    check("graines sans bac : la chair reste sur l'étagère, et on le dit",
          r["applied"] and "faute de bac" in r["message"]
          and _caisse(srv, "Tomato", "gate")["refus"]["compost"] == G.R_SANS_BAC, r["message"])
    r = srv.cmd_reserve({"verbe": "manger", "lot": 9999})
    check("lot parti : refus, pas une erreur", r["ok"] and not r["result"]["applied"])
    check("verbe ou lot mal formés : erreur",
          not any(srv.cmd_reserve(m)["ok"] for m in
                  ({"verbe": "vendre", "lot": 1}, {"verbe": "manger", "lot": True}, {"verbe": "manger"})))
    check("avant init : erreur", not SimServer().cmd_reserve({"verbe": "manger", "lot": 1})["ok"])


def proche(a, b):
    return abs(a - b) < 1e-9


def test_brins():
    print("\n[3] les brins")
    srv, gs, _ = _banc()
    places = _joueur(srv)["places_de_brin"]
    check("la table donne les places de chaque espèce à brins, et d'elles seules",
          places == {CATALOGUE[k].__name__: f.brins for k, f in FICHES.items() if f.organe == BRIN})
    basilic = next(p for p in gs["tiles"][0].plants if p.name == "Basilic")

    def vu(**msg):
        plantes = srv.cmd_snapshot(msg)["snapshot"]["plants"]
        return next(p for p in plantes if p["species"] == "Basil").get("brins_pris")

    check("rien de pris : clé absente", vu() is None)
    r = srv.cmd_action({"verb": "recolter", "params": {}, "target": {
        "tile": "RECOLTE", "x_cm": basilic.x_cm, "y_cm": basilic.y_cm, "brin": 5}})
    check("le brin visé part, lui seul", r["result"]["applied"] and vu() == [5], r["result"]["message"])
    check("même chose en delta", vu(delta=True) == [5] and vu(delta=True) == [5])
    gs["week"] += int(semaines_rabattu(basilic)) + 1
    check("il a repoussé : clé absente", vu() is None)


def test_banc_f5():
    print("\n[4] le banc F5, par le sous-process")
    s = ServerProc()
    s.send(cmd="init", config="recolte_gardee")
    snap = s.send(cmd="snapshot")["snapshot"]
    lots = {c["espece"]: c for c in snap["player"]["reserve"]}
    check("une réserve fraîche, séchée et gâtée",
          {c["etat"] for c in lots.values()} >= {"frais", "seche", "gate"})
    r = s.send(cmd="reserve", verbe="compost", lot=lots["CherryTree"]["id"])
    check("la commande est branchée, le snapshot suit",
          r["ok"] and r["result"]["applied"]
          and "CherryTree" not in {c["espece"] for c in r["snapshot"]["player"]["reserve"]},
          r["result"]["message"])
    pris = set()
    for p in snap["plants"]:
        r = s.send(cmd="action", verb="recolter", params={}, target={
            "tile": p["tile"], "x_cm": p["x_cm"], "y_cm": p["y_cm"]})["result"]
        if r["applied"]:
            pris.add(p["species"])
    organes = {FICHES[k].organe for k, c in CATALOGUE.items() if c.__name__ in pris}
    check("chaque pied se cueille, un par organe au moins",
          len(pris) == len(snap["plants"]) and organes == {f.organe for f in FICHES.values()} - {RIEN},
          sorted(pris))
    init = s.send(cmd="init", config="recolte_gardee")
    check("l'appentis est posé, sans semaine d'avance",
          init["world"]["appentis"] is not None and init["warmup"] == 0)
    check("deux ouvertures identiques", json.dumps(s.send(cmd="snapshot")["snapshot"]["player"])
          == json.dumps(snap["player"]))
    check("quit → exit 0", s.close() == 0)


if __name__ == "__main__":
    for t in (test_bloc, test_commande, test_brins, test_banc_f5):
        t()
    ko = [n for n, ok in _results if not ok]
    print(f"\n{len(_results) - len(ko)}/{len(_results)} OK" + (f" — ÉCHECS : {ko}" if ko else ""))
    sys.exit(1 if ko else 0)
