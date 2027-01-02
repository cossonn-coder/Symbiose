"""
SYMBIOSE — tests/test_automate_releve.py
L'automate laisse vivre la relève (DEC-23) et ses gestes LIBRES ne ratent plus (D219 c).

  [1] le désherbage épargne tout ligneux et le jeune d'une espèce posée ; il arrache encore
      l'herbe d'un an, et le jeune d'une espèce que personne n'a posée ;
  [2] l'ouverture relève les espèces posées ; allumer l'automate plus tard n'y ajoute pas
      l'herbe arrivée entre-temps ; une plante mise en terre par le joueur y entre, et son
      espèce y reste après sa mort ;
  [3] 60 semaines de monde `full` en LIBRE : aucune taille ratée, aucun geste à court de
      Vigueur, le joueur garde la sienne à chaque passage.

Lancement : depuis `data/code/`, `python3 -m tests.test_automate_releve`.
"""
from __future__ import annotations

from plants import PLANT_CATALOGUE, PERENNIAL_CATALOGUE
from sim import vigueur as V
from sim.actions import repiquer
from tools.jardinier_auto import marquer_jardin_cultive
from tools.jardinier_auto.perception import _ferale_cible
from tools.jardinier_auto.trace import journal
from tools.jardinier_auto.tutelle import especes_posees
from tools.simserver.server import SimServer
from world import make_container, planter_dans

J = "joueur_1"
SEMAINES = 60
_CATALOGUE = {**PLANT_CATALOGUE, **PERENNIAL_CATALOGUE}
_res = []


def check(nom, cond, detail=""):
    _res.append(bool(cond))
    print(f"  {'✅' if cond else '❌'} {nom}" + (f" — {detail}" if detail else ""))


def _serveur(config):
    srv = SimServer()
    srv.cmd_init({"config": config, "seed": 42})
    return srv


def _place_libre(tile):
    prises = {p.position for p in tile.plants}
    return next((r, c) for r in range(12) for c in range(12)
                if tile.is_valid_plot(r, c) and (r, c) not in prises)


def test_ce_qu_il_arrache():
    print("\n[1] ce que le désherbage arrache")
    tile = _serveur("smoke").engine.tiles[0]
    culture = next(p for p in tile.plants if p.is_alive)
    for cle, age, posee, attendu in (
            ("chene", 0.1, False, False), ("chene", 5.0, False, False),
            ("thym", 2.0, True, False),
            ("pissenlit", 0.5, True, False), ("pissenlit", 1.0, True, True),
            ("pissenlit", 0.5, False, True)):
        venue = tile.add_plant(_CATALOGUE[cle], *_place_libre(tile))
        venue.age_years = age
        venue.position = culture.position       # dans ses racines
        # Aucune parcelle déclarée cultivée : tout ce qui n'est pas `culture` est venu seul.
        cible = _ferale_cible(culture, [culture, venue], tile.tile_id, set(),
                              {cle} if posee else set(), 1)
        tile.plants.remove(venue)
        check(f"{cle} de {age} an, espèce {'posée' if posee else 'jamais posée'} : "
              f"{'arraché' if attendu else 'épargné'}", (cible is venue) == attendu)


def test_especes_posees():
    print("\n[2] espèces posées")
    e = _serveur("smoke").engine
    gs, tile = e.game_state, e.tiles[0]
    ouverture = especes_posees(gs, J)
    presentes = {p.plant_class for t in e.tiles for p in t.plants}
    check("l'ouverture relève ce qui pousse", ouverture
          and presentes <= {_CATALOGUE[cle] for cle in ouverture}, f"{sorted(ouverture)}")
    check("le pissenlit n'en est pas (le cas suivant veut dire quelque chose)",
          "pissenlit" not in ouverture)
    tile.add_plant(_CATALOGUE["pissenlit"], *_place_libre(tile))
    marquer_jardin_cultive(e, J)
    check("automate allumé tard : l'herbe déjà là n'est pas une espèce posée",
          "pissenlit" not in especes_posees(gs, J))
    pot = make_container("pot", "terreau", 2.0, 0.0, 0.0)
    plant = planter_dans(pot, _CATALOGUE["fraisier"])
    cause = repiquer(gs, J, pot, tile, *_place_libre(tile))
    plant.vitalite = 0.0
    check("repiquée par le joueur puis morte : son espèce reste posée",
          cause is not None and "fraisier" in especes_posees(gs, J))


def test_vigueur_libre():
    print(f"\n[3] {SEMAINES} semaines de `full` en LIBRE")
    srv = _serveur("full")
    gs = srv.engine.game_state
    srv.cmd_automate({"op": "on"})
    passage, ecarts = srv._automate.jouer_tick, []

    def jouer(engine):
        avant = V.ensure_player(gs, J)["courante"]
        passage(engine)
        ecarts.append(V.ensure_player(gs, J)["courante"] - avant)
    srv._automate.jouer_tick = jouer
    for _ in range(SEMAINES):
        srv.cmd_step_week({})
    # Une taille ne peut rater que faute de Vigueur ; un paillage, lui, rate aussi sans paillis.
    tailles = [x["resultat"] for x in journal(gs) if x.get("geste") == "tailler"]
    check("aucune taille ratée", tailles and "echec" not in tailles,
          f"{tailles.count('echec')} sur {len(tailles)}")
    check("la Vigueur du joueur est la même après chaque passage",
          len(ecarts) == SEMAINES and not any(ecarts))


def main() -> int:
    print("=== test_automate_releve ===")
    for fn in (test_ce_qu_il_arrache, test_especes_posees, test_vigueur_libre):
        fn()
    print(f"\n{sum(_res)}/{len(_res)} vérifications")
    return 0 if all(_res) else 1


if __name__ == "__main__":
    raise SystemExit(main())
