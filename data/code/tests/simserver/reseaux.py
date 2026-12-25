"""
SYMBIOSE — tests/simserver/reseaux.py
Section 36 : les RÉSEAUX DE CHAMPIGNONS au pont (réseaux fongiques ④, protocole 0.6.56).

Champs `reseau_racines`, `reseau_bois`, `reseau_humus`, `reseau_parasite` ; 9ᵉ champ de
`carpophores` ; `reseau_coupe` dans la réponse de `becher`. On vérifie la forme et la valeur
contre l'état du moteur, puis qu'une bêche dit ce qu'elle tranche, et rien quand elle refuse.
"""
from fields.fongique import REGISTRE_FONGIQUE
from fields.sous_sol.fiches_reseaux import FICHES
from tools.simserver.server import SimServer

from .harness import check

# Leur place dans l'état du moteur, écrite ici à la main : la table du pont est ce qu'on teste.
PLACES = {"reseau_racines": lambda eco: eco.reseaux["racines"],
          "reseau_bois": lambda eco: eco.mycelium.data,
          "reseau_humus": lambda eco: eco.reseaux["humus"],
          "reseau_parasite": lambda eco: eco.reseaux["parasite"]}
TUILE = "O"


def _lire(srv, champ, tuile=TUILE) -> list:
    return srv.cmd_fields({"field": champ})["tiles"][tuile]["values"]


def _verifie_champs(srv, gs) -> None:
    registre = srv.cmd_fields({})["fields"]
    check("les quatre réseaux au registre de `fields`, une fois chacun, et `mycelium` y reste",
          all(registre.count(f) == 1 for f in (*PLACES, "mycelium")))
    champs = {f: srv.cmd_fields({"field": f})["tiles"] for f in PLACES}
    check("chacun est celui du moteur, tuile par tuile et rang par rang", all(
        champs[f][tid]["values"] == [round(x, 4) for rang in lire(eco) for x in rang]
        and (champs[f][tid]["rows"], champs[f][tid]["cols"]) == (eco.rows, eco.cols)
        for f, lire in PLACES.items() for tid, eco in gs["eco"].items()))
    valeurs = {f: [x for tuile in champs[f].values() for x in tuile["values"]] for f in PLACES}
    check("de 0 à 1, chacun vivant quelque part, et pas deux pareils",
          all(0.0 <= min(v) and 0.0 < max(v) <= 1.0 for v in valeurs.values())
          and len({tuple(v) for v in valeurs.values()}) == 4,
          {f: max(v) for f, v in valeurs.items()})


def _verifie_beche(srv) -> None:
    """La même parcelle bêchée deux fois : pleine, puis déjà vide ; puis trois refus."""
    def becher(r, c) -> dict:
        return srv.cmd_action({"verb": "becher", "target": {"tile": TUILE, "r": r, "c": c},
                               "params": {}})["result"]

    eco = srv.engine.game_state["eco"][TUILE]
    blancs = ("reseau_racines", "reseau_bois", "reseau_humus")
    i = max(range(eco.rows * eco.cols), key=lambda k: _lire(srv, "reseau_racines")[k])
    r, c = divmod(i, eco.cols)
    refus = becher(r, c)
    check("sans bêche en main : refusé, `reseau_coupe` vaut 0",
          not refus["applied"] and refus["reseau_coupe"] == 0.0, refus.get("message"))
    assert srv.cmd_saisir_outil({"outil": "beche"})["result"]["applied"]
    avant = max(_lire(srv, champ)[i] for champ in blancs)
    fait = becher(r, c)
    check("bêché : `reseau_coupe` ∈ ]0, 1], au moins le plus fort des trois réseaux blancs",
          fait["applied"] and avant - 1e-4 <= fait["reseau_coupe"] <= 1.0 and avant > 0.0,
          f"{fait['reseau_coupe']} pour {avant}")
    check("… et il ne reste rien à lire sous la motte",
          all(_lire(srv, champ)[i] == 0.0 for champ in blancs))
    encore = becher(r, c)
    check("bêché de nouveau : plus rien à couper",
          encore["applied"] and encore["reseau_coupe"] == 0.0, encore["reseau_coupe"])
    dehors = becher(99, 99)
    check("hors de la tuile : refusé, 0", not dehors["applied"] and dehors["reseau_coupe"] == 0.0)
    autre = srv.cmd_action({"verb": "arroser", "target": {"tile": TUILE, "r": r, "c": c},
                            "params": {}})["result"]
    check("les autres gestes n'ont pas cette clé", "reseau_coupe" not in autre)


def _verifie_champignons(srv, gs) -> None:
    """Un automne : au moins deux réseaux ont sorti les leurs."""
    vus = {}
    while gs["week"] < 40:
        snap = srv.cmd_step_week({})["snapshot"]
        for champignons in snap["carpophores"].values():
            for champignon in champignons:
                vus.setdefault(champignon[6], set()).add((len(champignon), champignon[8]))
    check("`carpophores` : neuf champs, le dernier est le réseau de l'espèce", vus and all(
        formes == {(9, REGISTRE_FONGIQUE[espece].reseau)} for espece, formes in vus.items()), vus)
    check("… et plusieurs réseaux en ont sorti",
          len({reseau for formes in vus.values() for _, reseau in formes}) >= 2)
    phrases = srv.cmd_legende({})["champignon"]["reseaux"]
    check("la légende dit de quoi vit chaque réseau, une phrase différente pour chacun",
          set(phrases) == set(FICHES) and all(phrases.values())
          and len(set(phrases.values())) == len(FICHES), phrases)


def test_reseaux_pont():
    print("[les réseaux de champignons au pont — réseaux fongiques ④, 0.6.56]")
    srv = SimServer()
    srv.cmd_init({"seed": 7, "config": "full", "vigueur_infinie": True})
    gs = srv.engine.game_state
    for _ in range(4):
        srv.cmd_step_week({})
    _verifie_champs(srv, gs)
    _verifie_beche(srv)
    _verifie_champignons(srv, gs)
