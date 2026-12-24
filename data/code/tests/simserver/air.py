"""
SYMBIOSE — tests/simserver/air.py
Section 34 : L'AIR QUI SÈCHE au pont (sprint éponyme ③, protocole 0.6.54).

  - genres neufs de `temps_impose` (`beau`, `canicule`, `vent`) : le bloc `weather` et la
    fenêtre `ciel` les disent, avec leur chaleur et leur vent ;
  - option d'init `sans_abri` : ce qui est refusé (ce qu'elle FAIT : `tests/test_sans_abri.py`) ;
  - `drainer` : trois réponses selon ce que la terre avait à rendre, et l'eau qui part ;
  - `deriver` : la réponse change quand l'eau coulait déjà sous le terrain.
"""
import json

from sim.vigueur import ensure_player
from sim.weather import CALME, temp_norm, weather_state
from tools.simserver import SimServer

from .harness import check, ServerProc

SEED = 42


def _options() -> None:
    s = ServerProc()
    refus = [s.send(cmd="init", config="smoke", sans_abri=v) for v in ("oui", 1, 0, [], {})]
    check("sans_abri mal écrite : `ok: false`, et l'erreur dit quoi écrire",
          all(r["ok"] is False and "sans_abri" in r["error"] and "true ou false" in r["error"]
              for r in refus), refus[0])
    refus = s.send(cmd="init", config="smoke", temps_impose={"12": "tempete"})
    check("genre inconnu : refusé, l'erreur cite les six genres", refus["ok"] is False and all(
        g in refus["error"] for g in ("sec", "pluie", "gel", "beau", "canicule", "vent")), refus)
    check("le pont y survit, et accepte l'option juste",
          s.send(cmd="init", config="smoke", sans_abri=True)["ok"] is True)
    s.send(cmd="quit")
    check("quit options → exit 0", s.close() == 0)


def _genres() -> None:
    """Six semaines d'une partie : chaque genre neuf, lu comme le joueur le voit."""
    s = ServerProc()
    s.send(cmd="init", config="smoke", seed=SEED, temps_impose={
        "3": "beau", "4": "canicule", "5": "beau", "6": "vent"})
    vus = {}
    for _ in range(6):
        snap = s.send(cmd="step_week")["snapshot"]
        vus[snap["week_in_year"]] = snap
    s.send(cmd="quit")
    s.close()
    noms = {3: "Beau temps", 4: "Canicule", 5: "Beau temps", 6: "Tempête"}
    check("`weather` et `ciel` montrent le temps demandé, la semaine demandée",
          all(vus[w]["weather"]["kind"] == vus[w]["ciel"]["evenement_courant"] == nom
              for w, nom in noms.items()), {w: vus[w]["weather"]["kind"] for w in noms})
    normale = weather_state(SEED, 3, CALME)[1]          # l'écran 4 montre la semaine 3
    check("canicule : 7 °C de plus que le même jour par beau temps",
          abs(vus[4]["weather"]["t_air"] - normale - 7.0) < 0.02,
          f"{vus[4]['weather']['t_air']} pour {normale:.2f} [normale nue {temp_norm(3):.1f}]")
    forces = {w: vus[w]["weather"]["wind"]["force"] for w in noms}
    check("vent : un coup de vent, plus fort que les autres semaines",
          forces[6] > 0.9 > max(forces[w] for w in (3, 4, 5)), forces)
    annonces = {w: {x["kind"] for x in vus[w]["ciel"]["signes"]} for w in (3, 4)}
    check("la fenêtre annonce la canicule puis la tempête, jamais le beau temps",
          annonces == {3: {"Canicule"}, 4: {"Tempête"}}, annonces)


def _drainer() -> None:
    """Banc `deux_terres` : quatre semaines de pluie, l'argile est gorgée sans flaque."""
    def monte():
        srv = SimServer()
        srv.cmd_init({"config": "deux_terres", "seed": SEED, "vigueur_infinie": True,
                      "temps_impose": {**{str(w): "pluie" for w in range(2, 6)}, "6": "beau"}})
        for _ in range(4):
            srv.cmd_step_week({})
        return srv

    def lu(srv, champ, tuile="ARGILE", r=4, c=5):
        grille = srv.cmd_fields({"field": champ})["tiles"][tuile]
        return grille["values"][r * grille["cols"] + c]

    def draine(srv, tuile="ARGILE"):
        return srv.cmd_action({"verb": "drainer",
                               "target": {"tile": tuile, "r": 4, "c": 5}})["result"]

    srv, temoin = monte(), monte()
    avant = {f: lu(srv, f) for f in ("eau_haut", "eau_milieu", "eau_fond", "eau_surface")}
    voisine = lu(srv, "eau_haut", c=6)
    check("l'argile est gorgée, sans flaque",
          avant["eau_haut"] > 1.05 and avant["eau_surface"] == 0.0, avant)
    r = draine(srv)
    check("de l'eau en trop, pas de flaque : « l'air revient »", r["applied"] is True
          and r["message"] == "drainé : l'eau en trop s'en va, l'air revient", r["message"])
    check("le haut et le milieu gardent leur réserve pleine, sans plus",
          lu(srv, "eau_haut") == 1.0 and lu(srv, "eau_milieu") == min(1.0, avant["eau_milieu"]),
          f"{lu(srv, 'eau_haut')} et {lu(srv, 'eau_milieu')}")
    check("le fond et la parcelle voisine ne bougent pas",
          lu(srv, "eau_fond") == avant["eau_fond"] and lu(srv, "eau_haut", c=6) == voisine)
    r = draine(srv)
    check("drainée une seconde fois : le geste passe et coûte, la terre n'avait rien en trop",
          r["applied"] is True and r["cost"] > 0.0
          and r["message"] == "la terre n'avait pas d'eau en trop", r)
    for partie in (srv, temoin):
        partie.cmd_step_week({})
    check("une semaine plus tard, plus d'air que sans le geste",
          lu(srv, "eau_haut") < lu(temoin, "eau_haut") - 0.05,
          f"{lu(srv, 'eau_haut')} contre {lu(temoin, 'eau_haut')}")
    srv.engine.game_state["eco"]["TERRE"].eau_surface.set(4, 5, 0.5)
    r = draine(srv, "TERRE")
    check("une flaque : la phrase d'avant, et plus de flaque",
          r["message"] == "drainé : la flaque s'écoule, le marais recule"
          and lu(srv, "eau_surface", "TERRE") == 0.0, r["message"])


def _drainer_sans_force() -> None:
    srv = SimServer()
    srv.cmd_init({"config": "deux_terres", "seed": SEED})
    gs = srv.engine.game_state
    eco = gs["eco"]["ARGILE"]
    eco.humidite.fill(3.0)
    ensure_player(gs, gs["current_player"])["courante"] = 0.0
    r = srv.cmd_action({"verb": "drainer", "target": {"tile": "ARGILE", "r": 4, "c": 5}})["result"]
    check("sans Vigueur : refusé, l'eau reste", r["applied"] is False
          and eco.humidite.at_plot(4, 5) == 3.0, r["message"])


def _deriver() -> None:
    """Banc `peripherie`, bord est : une rivière 40 cm au-dessus de la terre."""
    srv = SimServer()
    srv.cmd_init({"config": "peripherie", "seed": SEED, "vigueur_infinie": True})
    est = srv.engine.game_state["ceinture"][1]
    lignes, reponses = [est["ligne_eau"]], []
    for _ in range(3):
        reponses.append(srv.cmd_action({"verb": "deriver", "target": {"cote": 1}})["result"])
        lignes.append(est["ligne_eau"])
    deja = ["déjà plus bas que la terre" in r["message"] for r in reponses]
    check("dériver : ne parle d'eau déjà basse que si elle l'était AVANT le geste",
          deja == [ligne < 0.0 for ligne in lignes[:3]] == [False, False, True],
          json.dumps([r["message"] for r in reponses], ensure_ascii=False))
    check("il passe, coûte et abaisse l'eau dans tous les cas",
          all(r["applied"] and r["cost"] > 0.0 for r in reponses)
          and lignes == sorted(lignes, reverse=True) and len(set(lignes)) == 4, lignes)


def test_air_pont():
    print("[l'air qui sèche au pont — ③, 0.6.54]")
    _options()
    _genres()
    _drainer()
    _drainer_sans_force()
    _deriver()
