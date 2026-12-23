"""
SYMBIOSE — tests/simserver/corps.py
Le CORPS du jardinier en mots (économie de la Vigueur ④, D192 §4, protocole 0.6.50) :
`player.corps` = {faim, forme, repos}. On vérifie les paliers, l'absence de tout nombre,
la fatigue qui survit au passage de semaine, et la lecture pure.
"""
from sim import corps as C, vigueur as V
from tools.simserver.corps_pont import bloc_corps

from .harness import check, ServerProc

J = "joueur_1"


def _gs(**etat):
    gs = {}
    V.ensure_corps(gs, J).update(etat)
    return gs


def _mot(cle, **etat):
    return bloc_corps(_gs(**etat), J)[cle]


def test_corps_pont():
    print("[corps en mots — économie de la Vigueur ④, 0.6.50]")
    s = ServerProc()
    s.send(cmd="init", seed=42)
    snap = s.send(cmd="snapshot")["snapshot"]
    check("départ : affamé, rouillé, reposé",
          snap["player"].get("corps") == {"faim": "affamé", "forme": "rouillé",
                                          "repos": "reposé"}, snap["player"].get("corps"))
    sans = {}
    V.ensure_player(sans, J)
    check("joueur sans corps, ou aucun joueur : None, rien n'est créé",
          bloc_corps(sans, J) is None and "corps" not in sans["vigueur"][J]
          and bloc_corps({}, J) is None)

    check("trois mots de faim", [_mot("faim", faim=f) for f in (0.1, 0.5, 1.0)]
          == ["rassasié", "un creux", "affamé"])
    check("trois mots de forme", [_mot("forme", forme=f) for f in (0.1, 0.5, 0.9)]
          == ["rouillé", "en forme", "endurci"])
    check("trois mots de repos, aux bornes du moteur",
          [_mot("repos", effort=e) for e in (0.0, C.EFFORT_REPOS, C.EFFORT_PLEIN)]
          == ["reposé", "au travail", "fourbu"])

    gs = _gs(effort=C.EFFORT_PLEIN)
    avant = {**gs["vigueur"][J]["corps"]}
    bloc_corps(gs, J)
    check("lecture pure", gs["vigueur"][J]["corps"] == avant)
    V.tick_player_vigueur(gs)
    check("au sortir d'une grosse semaine : fourbu, pas reposé",
          bloc_corps(gs, J)["repos"] == "fourbu")
    V.tick_player_vigueur(gs)
    check("après une semaine calme entière : reposé", bloc_corps(gs, J)["repos"] == "reposé")

    # Recette F5, point 2 : à travailler régulièrement, le mot change en quelques semaines.
    gs, mots = _gs(), []
    for _ in range(20):
        gs["vigueur"][J]["corps"]["effort"] = 25.0
        V.tick_player_vigueur(gs)
        mots.append(bloc_corps(gs, J)["forme"])
    check("travail régulier : en forme à la 4e semaine, endurci à la 14e",
          mots.index("en forme") == 3 and mots.index("endurci") == 13,
          f"{mots.index('en forme') + 1}, {mots.index('endurci') + 1}")
    s.send(cmd="quit")
    check("quit corps → exit 0", s.close() == 0)
