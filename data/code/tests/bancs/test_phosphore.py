"""
SYMBIOSE — tests/bancs/test_phosphore.py
Le banc `phosphore` (nourriture et racines ④, exigence EX-20), joué par le pont.

  A. la mise en scène : la même terre deux fois, sauf le phosphore du haut ;
  B. ce qu'il montre : tout le monde est pourpre au sortir de l'hiver. En terre riche c'est
     le froid, et les feuilles reverdissent ; en terre pauvre c'est la terre, et elles restent.

La graine n'y change que la semaine où la terre se réchauffe : les plantes suivent toutes la
même pente, et les trois graines valent à peu près une seule mesure.

Lancement (depuis data/code/) :  python3 -m tests.bancs.test_phosphore [graine …]
(les trois graines d'EX-20 par défaut : 42 7 2026)
"""
import sys

from bancs import BANCS
from bancs.racines import JARDIN
from sim.signes_corpus import VOIX_POURPRE
from tools.simserver import SimServer

TUILES = ("RICHE", "PAUVRE")
PIEDS = 9
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail != "" else ""))


def _monte(graine):
    srv = SimServer()
    rep = srv.cmd_init({"config": "phosphore", "seed": graine})
    assert rep["ok"], rep
    return srv, rep


def test_mise_en_scene():
    print("\n[A] la même terre deux fois, sauf le phosphore du haut")
    srv, rep = _monte(42)
    gs = srv.engine.game_state
    check("au registre des bancs", "phosphore" in BANCS)
    check("départ en semaine 1, sans attente, ni herbes sauvages ni ceinture",
          gs["week"] == 1 and rep["warmup"] == 0 and gs["feral_off"]
          and gs.get("ceinture") is None)
    champs = {nom: [set(srv.cmd_fields({"field": nom})["tiles"][t]["values"]) for t in TUILES]
              for nom in ("n", "p", "k", "ph", "altitude", "temperature_sol", "eau_haut",
                          "n_milieu", "p_milieu", "k_milieu", "n_fond", "p_fond", "k_fond")}
    check("en haut : 0,8 de phosphore, l'équilibre de la terre, contre 0,08",
          champs.pop("p") == [{0.8}, {0.08}])
    check("tout le reste est pareil, dessous compris",
          all(riche == pauvre and len(riche) == 1 for riche, pauvre in champs.values()), champs)
    check("azote, potassium et acidité du jardin",
          all(champs[nom][0] == {JARDIN["terre"][nom]} for nom in ("n", "k", "ph")))
    check("la terre sort de l'hiver", champs["temperature_sol"][0] == {0.0})
    plantes = [sorted((p.name, p.position, p.age_weeks, p.current_stage) for p in t.plants)
               for t in gs["tiles"]]
    check("les mêmes neuf plantains", plantes[0] == plantes[1] and len(plantes[0]) == PIEDS)


def test_ex20(graine):
    print(f"\n[B] EX-20, graine {graine}, de la semaine 1 à la semaine 20")
    srv, _ = _monte(graine)
    suite = {t: [] for t in TUILES}      # par semaine : (vivantes, pourpres, causes)
    accord = True
    for _ in range(19):
        plants = [p for p in srv.cmd_step_week({})["snapshot"]["plants"] if not p["dead"]]
        for t in TUILES:
            ici = [p for p in plants if p["tile"] == t]
            pourpres = [p for p in ici if any(s["cause"] == "pourpre" for s in p["leaf_symptoms"])]
            accord &= pourpres == [p for p in ici if "cause_pourpre" in p]
            suite[t].append((len(ici), len(pourpres), {p["cause_pourpre"] for p in pourpres}))
    riche, pauvre = suite["RICHE"], suite["PAUVRE"]              # indice 0 = la semaine 2
    vert = next((i + 2 for i, (_, n, _) in enumerate(riche) if n == 0), None)
    check("terre riche : toutes pourpres, puis plus aucune avant la semaine 8",
          riche[0][:2] == (PIEDS, PIEDS) and vert is not None and vert <= 8
          and not any(n for _, n, _ in riche[vert - 2:]), f"vertes dès la semaine {vert}")
    check("terre pauvre : toutes le sont encore en semaine 20",
          pauvre[-1][:2] == (PIEDS, PIEDS), f"{pauvre[-1][1]} sur {pauvre[-1][0]}")
    causes = {t: set().union(*(c for *_, c in s)) for t, s in suite.items()}
    check("la cause : le froid d'un côté, la terre de l'autre",
          causes == {"RICHE": {"froid"}, "PAUVRE": {"pauvre"}}, causes)
    check("jamais de cause sans pourpre, ni de pourpre sans cause", accord)
    check("chaque cause a sa phrase dans la légende",
          srv.cmd_legende({})["voix_pourpre"] == VOIX_POURPRE
          and set(VOIX_POURPRE) == set().union(*causes.values()))


def main(graines) -> int:
    test_mise_en_scene()
    for graine in graines:
        test_ex20(graine)
    n_ok = sum(ok for _, ok in _results)
    print(f"\n[test_phosphore] {n_ok}/{len(_results)} OK")
    return 0 if n_ok == len(_results) else 1


if __name__ == "__main__":
    sys.exit(main([int(a) for a in sys.argv[1:]] or [42, 7, 2026]))
