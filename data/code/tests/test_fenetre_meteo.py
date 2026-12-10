"""
SYMBIOSE — tests/test_fenetre_meteo.py
Suite ciblée du tronçon ③ du sprint FENÊTRE MÉTÉO & GIROUETTE (conception
`docs/joueur/interface/conception_fenetre_meteo_rose.md` §3.1-§3.4) : la chaîne
« voir la pluie → palier 1 `météo` → lettre de Gaston → lien → fenêtre → girouette à
l'Atelier → palier 2 → 2ᵉ lettre → anémomètre ».

Vérifie :
  A. Voie A seule (survol pendant la pluie, puis après) → palier 1.
  B. Voie B seule (plante assoiffée, pluie, même plante sans le signe) → palier 1.
  C. Sans pluie → rien ; survol trop tardif → rien.
  D. Idempotence (concept déjà connu → aucune écriture).
  E. `lettre_ciel_gaston` arrive au palier 1 ; son lien pose `fenetre_meteo` et la
     clôt SANS `step_week` ; 2ᵉ clic = no-op.
  F. Girouette absente de l'offre avant la fenêtre, présente après ; l'achat pose
     `posseder_girouette` et fait connaître sa fiche.
  G. Palier 2 (deux preuves `météo`) → `lettre_anemometre_gaston` → `anemometre`.
  H. Pont : le snapshot expose les trois booléens ; `lettre_action` ; op debug.

Hors tick, déterministe (la pluie est une fonction pure de la seed).
Usage (depuis data/code/) : python3 -m tests.test_fenetre_meteo
"""
from __future__ import annotations

import sys

from sim import lettres_action as LA
from sim import maitrise as M
from sim import outils, quetes as Q, vigueur
from sim.champignon_role import semaine_pluvieuse
from sim.observation_pluie import noter_survol, CONCEPT
from tools.simserver.fenetre_meteo_pont import bloc_instruments

_results = []
P = "joueur_test"
SEED = 1521550718
ZONE = ("T0", 2, 3)


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {name}" + (f" — {detail}" if detail else ""))


def _gs(vig: float = 100.0) -> dict:
    gs = {"seed": SEED, "week": 1}       # tôt : peu de lettres de saison (plafond)
    vigueur.ensure_player(gs, P)["courante"] = vig
    return gs


def _pluies(n: int = 120) -> list:
    return [w for w in range(1, n) if semaine_pluvieuse({"seed": SEED}, w)]


def _seche_puis_pluie():
    """(s0, w, s) : s0 sèche, une pluie w > s0, s > w sèche ; aucune pluie à s0."""
    pl = set(_pluies())
    for s0 in range(2, 100):
        if s0 in pl:
            continue
        w = next(x for x in range(s0 + 1, 120) if x in pl)
        s = next(x for x in range(w + 1, 120) if x not in pl)
        if s > w + 3:                       # hors fenêtre de la voie A, par prudence
            return s0, w, s
    raise AssertionError("aucun motif sec/pluie/sec")


def test_voie_a():
    print("\n[A] voie A : survol pendant la pluie, puis après")
    gs = _gs()
    w = _pluies()[0]
    check("survol pendant la pluie : pas encore", not noter_survol(gs, P, w, ZONE, None))
    check("survol 2 semaines après → découverte", noter_survol(gs, P, w + 2, (), None))
    check("palier 1 `météo`", M.palier(gs, P, CONCEPT) == 1)


def test_voie_b():
    print("\n[B] voie B : plante assoiffée, pluie, même plante redressée")
    gs = _gs()
    s0, w, s = _seche_puis_pluie()
    noter_survol(gs, P, s0, ZONE, "secheresse")
    check("autre lieu sans le signe : rien", not noter_survol(gs, P, s, ("T0", 0, 0), None))
    check("même plante encore flétrie : rien", not noter_survol(gs, P, s, ZONE, "secheresse"))
    noter_survol(gs, P, s0, ZONE, "secheresse")          # on reprend l'observation
    check("même lieu, signe parti, après la pluie → découverte",
          noter_survol(gs, P, s, ZONE, None), f"s0={s0} pluie={w} s={s}")
    check("palier 1 `météo`", M.palier(gs, P, CONCEPT) == 1)


def test_sans_pluie():
    print("\n[C] sans pluie, rien")
    pl = set(_pluies())
    gs = _gs()
    s0 = next(x for x in range(2, 100) if all(y not in pl for y in range(x, x + 3)))
    noter_survol(gs, P, s0, ZONE, "secheresse")
    check("signe parti mais sans pluie entre : rien",
          not noter_survol(gs, P, s0 + 2, ZONE, None))
    gs2 = _gs()
    w = _pluies()[0]
    noter_survol(gs2, P, w, ZONE, None)
    check("survol 4 semaines après la pluie : trop tard (si sèche)",
          (w + 4) in pl or not noter_survol(gs2, P, w + 4, ZONE, None))
    check("aucun palier", M.palier(gs, P, CONCEPT) == 0)
    gs3 = _gs()
    noter_survol(gs3, P, s0, ZONE, None)                 # semaine sèche, pas de signe
    check("survol sans rien d'utile : aucune clé créée", "observation_pluie" not in gs3)


def test_idempotence():
    print("\n[D] idempotence")
    gs = _gs()
    M.decouvrir(gs, P, CONCEPT)
    avant = dict(gs)
    check("concept déjà connu → False", not noter_survol(gs, P, _pluies()[0], ZONE, None))
    check("aucune écriture", gs.keys() == avant.keys())


def _lettre_ciel(gs) -> list:
    M.decouvrir(gs, P, CONCEPT)
    return Q.evaluer_declencheurs(gs, P)


def test_lettre_ciel():
    print("\n[E] lettre du ciel : arrivée, lien, clôture immédiate")
    gs = _gs()
    check("pas de lettre avant le palier", "lettre_ciel_gaston" not in Q.evaluer_declencheurs(gs, P))
    gs = _gs()
    ouvertes = _lettre_ciel(gs)
    check("lettre_ciel_gaston arrive au palier 1", "lettre_ciel_gaston" in ouvertes, f"{ouvertes}")
    item = next(l for l in Q.etat_courrier(gs) if l["id"] == "lettre_ciel_gaston")
    check("le courrier porte le lien", item.get("action") == {"id": "lettre_ciel_gaston",
                                                              "libelle": "regarder le ciel"})
    check("atteignable, pas accomplie", item["atteignable"] and not item["accomplie"])
    check("fenêtre fermée avant le clic", not bloc_instruments(gs, P)["fenetre_meteo"])
    check("clic → action faite", LA.declencher(gs, P, "lettre_ciel_gaston"))
    check("fenêtre ouverte sans step_week", bloc_instruments(gs, P)["fenetre_meteo"])
    item = next(l for l in Q.etat_courrier(gs) if l["id"] == "lettre_ciel_gaston")
    check("lettre close, lien retiré", item["accomplie"] and "action" not in item)
    check("2ᵉ clic = no-op", not LA.declencher(gs, P, "lettre_ciel_gaston"))
    check("remettre_recompenses ne re-verse rien", Q.remettre_recompenses(gs, P) == [])


def test_girouette():
    print("\n[F] girouette à l'Atelier")
    gs = _gs()
    check("absente de l'offre avant la fenêtre", "girouette" not in outils.offre_outils(gs, P))
    check("achat refusé avant la fenêtre", not outils.acquerir_outil(gs, P, "girouette"))
    _lettre_ciel(gs)
    LA.declencher(gs, P, "lettre_ciel_gaston")
    check("présente après", "girouette" in outils.offre_outils(gs, P))
    check("achat", outils.acquerir_outil(gs, P, "girouette"))
    check("posseder_girouette → booléen", bloc_instruments(gs, P)["girouette"])
    check("fiche girouette connue", M.palier(gs, P, "girouette") >= 1)


def test_anemometre():
    print("\n[G] palier 2 → 2ᵉ lettre → anémomètre")
    gs = _gs()
    _lettre_ciel(gs)
    LA.declencher(gs, P, "lettre_ciel_gaston")
    check("pas de 2ᵉ lettre au palier 1",
          "lettre_anemometre_gaston" not in Q.evaluer_declencheurs(gs, P))
    M.enregistrer_preuve(gs, P, CONCEPT)
    M.enregistrer_preuve(gs, P, CONCEPT)
    check("palier 2 `météo`", M.palier(gs, P, CONCEPT) == 2)
    check("lettre_anemometre_gaston arrive",
          "lettre_anemometre_gaston" in Q.evaluer_declencheurs(gs, P))
    check("lien → anémomètre", LA.declencher(gs, P, "lettre_anemometre_gaston")
          and bloc_instruments(gs, P)["anemometre"])
    check("fiche anémomètre connue", M.palier(gs, P, "anémomètre") >= 1)


def test_pont():
    print("\n[H] pont : snapshot, lettre_action, op debug")
    from tools.simserver.server import SimServer
    srv = SimServer()
    srv.cmd_init({"config": "smoke", "seed": SEED})
    snap = srv.cmd_snapshot({})["snapshot"]
    check("snapshot : trois booléens faux", all(
        snap["player"].get(k) is False for k in ("fenetre_meteo", "girouette", "anemometre")),
        f"{ {k: snap['player'].get(k) for k in ('fenetre_meteo', 'girouette', 'anemometre')} }")
    rep = srv.cmd_lettre_action({"id": "lettre_ciel_gaston"})
    check("lettre_action sans lettre reçue : no-op", rep["ok"] and not rep["fait"])
    gs = srv.engine.game_state
    joueur = gs["current_player"]
    M.decouvrir(gs, joueur, CONCEPT)
    Q.evaluer_declencheurs(gs, joueur)
    # Trajet RÉEL de la vue : l'id envoyé est celui que le courrier met dans le lien
    # (bug F5 2026-12-10 : le lien portait l'id de l'action, le moteur ne trouvait rien).
    lien = next(l["action"]["id"] for l in Q.etat_courrier(gs) if "action" in l)
    rep = srv.cmd_lettre_action({"id": lien})
    check("lien du courrier → fenêtre", rep["fait"] and rep["fenetre_meteo"], f"id={lien}")
    rep = srv.cmd_debug({"op": "instruments_meteo"})
    check("op debug : les trois d'un coup", rep["ok"] and rep["girouette"] and rep["anemometre"])
    snap = srv.cmd_snapshot({})["snapshot"]
    check("snapshot : trois booléens vrais", all(
        snap["player"][k] for k in ("fenetre_meteo", "girouette", "anemometre")))


if __name__ == "__main__":
    print("=" * 60)
    print("SYMBIOSE — Fenêtre météo ③ (palier 1, lettres de Gaston, girouette)")
    print("=" * 60)
    for t in (test_voie_a, test_voie_b, test_sans_pluie, test_idempotence,
              test_lettre_ciel, test_girouette, test_anemometre, test_pont):
        t()
    ko = [n for n, ok in _results if not ok]
    print(f"\n{len(_results) - len(ko)}/{len(_results)} OK")
    sys.exit(1 if ko else 0)
