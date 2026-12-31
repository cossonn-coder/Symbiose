"""
SYMBIOSE — tests/test_chronique.py
Chronique des espèces (D127, tronçon ②) : `tools/simserver/chronique.py`.

1. Logique pure sur un faux monde (rapide, exact) : mort appariée à sa cause du log,
   mort sans ligne de log (`non_consignee`), mort par geste entre deux ticks
   (`joueur`, ou `automate`), disparition puis retour au registre, levées comptées,
   morts de moins d'un an à part.
2. Serveur réel, banc `smoke` sur un peu plus d'un an : une annuelle disparaît,
   le texte est rendu, le rapport reste sérialisable, aucune cause « conflit ».
3. Résumé d'une page (rapports courts ①) : 160 ans fabriqués, plus durs que la partie de
   162 ans de Nico, tiennent sous 5 Ko, et le résumé se refait du seul JSON.
4. Qui a tué : un vrai `deraciner` de l'automate, un vrai du joueur, au serveur.
5. Quelle version tourne : dépôt, copie de travail, branche rangée, hors dépôt.

Lancement : `python3 -m tests.test_chronique` depuis `data/code/`.
"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path
from types import SimpleNamespace as NS

from plants.catalogue import PLANT_CATALOGUE, PERENNIAL_CATALOGUE
from tools.simserver.chronique import AUTOMATE, Chronique, JOUEUR, NON_CONSIGNEE
from tools.simserver.chronique_resume import ARBRES, resumer
from tools.simserver.lancement import INCONNU, LANCEMENT, commit_court

ECHECS = []


def check(nom, ok, detail=""):
    print(("  ok   " if ok else "  ÉCHEC ") + nom + ("" if ok else f" — {detail}"))
    if not ok:
        ECHECS.append(nom)


TOMATE = PLANT_CATALOGUE["tomate"]


def _plante(r, c, age=10, ans=None):
    """`age` = semaines DANS le stade (`age_weeks`) ; `ans` = âge vrai (`age_years`)."""
    return NS(plant_class=TOMATE, position=(r, c), is_alive=True, age_weeks=age,
              age_years=age / 52.0 if ans is None else ans)


def test_logique():
    a, b, c = _plante(1, 1), _plante(2, 2), _plante(3, 3, age=0, ans=2.5)
    tuile = NS(tile_id="T0", plants=[a, b, c])
    engine = NS(game_state={"tiles": [tuile], "week": 1})
    ch = Chronique()

    # Tick de la semaine 1 : `a` meurt mangée (log), `b` meurt sans ligne de log.
    ch.avant_tick(engine)
    a.is_alive = b.is_alive = False
    engine.game_state["week"] = 2
    ch.apres_tick(engine, ["  [T0]",
                           f"    ✗ Santé {TOMATE.name}@(1, 1) -1 [herbivorie p=0.40] → meurt"])
    morts = ch._annee["morts"]["tomate"]
    check("mort appariée à sa cause du log", morts.get("herbivorie") == 1, dict(morts))
    check("mort sans log = non_consignee", morts.get(NON_CONSIGNEE) == 1, dict(morts))
    check("pas encore disparue (c vit)", not ch.registre, ch.registre)

    # Entre deux ticks : le joueur arrache `c`, la dernière → disparition hors tick.
    tuile.plants.remove(c)
    ch.avant_tick(engine)
    check("geste entre deux ticks = joueur", morts.get(JOUEUR) == 1, dict(morts))
    jeunes = ch._annee["morts_jeunes"]["tomate"]
    check("moins d'un an : `a` et `b`, pas `c` (2,5 ans, 0 semaine dans son stade)",
          jeunes == {"herbivorie": 1, NON_CONSIGNEE: 1}, dict(jeunes))
    r = ch.registre[-1] if ch.registre else {}
    check("disparition au registre (cause, âge, tuile)",
          r.get("quoi") == "disparition" and r.get("cause") == JOUEUR
          and r.get("age_ans") == 2.5 and r.get("tuile") == "T0", r)
    # D140 g1 : l'âge vrai (2,5 ans), pas les semaines du stade (0).
    check("texte : âge vrai en années", "2,5 ans d'âge" in ch.texte(),
          ch.texte())

    # Tick suivant : une tomate lève → levée comptée + retour au registre.
    tuile.plants.append(_plante(4, 4, age=0))
    engine.game_state["week"] = 3
    ch.apres_tick(engine, [])
    check("levée comptée", ch._annee["levees"]["tomate"] == 1, ch._annee["levees"])
    check("retour au registre", ch.registre[-1]["quoi"] == "retour", ch.registre)

    # Lecture seule : le log n'est ni vidé ni modifié (le serveur le vide APRÈS).
    log = ["  [T0]", "    🌱 Tomate@(4, 4) → [PLANTULE]"]
    copie = list(log)
    ch.apres_tick(engine, log)
    check("le log n'est pas touché", log == copie, log)


def test_froid_sans_entete():
    """D140 C.7 : la nuit froide est écrite AVANT les en-têtes `[T0]` du tick
    (boucle.py) → lignes sans tuile. Deux tuiles, même tomate fondatrice au même
    plot : chacune meurt avec sa cause (froid / gel), jamais `non_consignee`."""
    a, b = _plante(2, 2, age=0), _plante(2, 2, age=0)
    t0, t1 = NS(tile_id="T0", plants=[a]), NS(tile_id="T1", plants=[b])
    engine = NS(game_state={"tiles": [t0, t1], "week": 1})
    ch = Chronique()
    ch.avant_tick(engine)
    a.is_alive = b.is_alive = False
    engine.game_state["week"] = 2
    ch.apres_tick(engine, [
        f"  ✗ Santé {TOMATE.name}@(2, 2) -2.8 [froid (lésion sans gel)] → meurt",
        f"  ✗ Santé {TOMATE.name}@(2, 2) -1.9 [gel (tissu tendre)] → meurt",
        "  [T0]", "  [T1]"])
    morts = ch._annee["morts"]["tomate"]
    check("mort par froid consignée « froid »", morts.get("froid") == 1, dict(morts))
    check("mort par gel consignée « gel »", morts.get("gel") == 1, dict(morts))
    check("aucune non_consignee", NON_CONSIGNEE not in morts, dict(morts))


def test_serveur():
    from tools.simserver.server import SimServer
    srv = SimServer()
    srv.cmd_init({"config": "smoke", "seed": 42})
    for _ in range(60):
        assert srv.cmd_step_week({}).get("ok")
    rep = srv.cmd_perf_report({})
    check("rapport sérialisable pour le pont", bool(json.dumps(rep)))
    ch = rep["chronique"]
    check("texte composé", ch["texte"].startswith("[chronique]") and "Registre" in ch["texte"])
    check("un bilan annuel", len(ch["brut"]["annees"]) == 1, ch["brut"]["annees"])
    disp = [r for r in ch["brut"]["registre"] if r["quoi"] == "disparition"]
    check("une espèce disparaît sur le banc court", len(disp) >= 1, ch["brut"]["registre"])
    causes = {c for b in ch["brut"]["annees"] for cs in b["morts"].values() for c in cs}
    check("aucune cause « conflit »", "conflit" not in causes, causes)
    check("le bilan voit des espèces au-delà du top 3",
          len(ch["brut"]["annees"][0]["vivants"]) > 3, ch["brut"]["annees"][0]["vivants"])


def _brut_160_ans() -> dict:
    """160 bilans et une année entamée, fabriqués pour peser : 12 espèces vivantes, toutes
    les autres éteintes, chacune une année différente et après des retours ; toutes les
    causes tuent, y compris chaque espèce d'arbre. Les arbres meurent vieux, le reste jeune."""
    cles = sorted([*PLANT_CATALOGUE, *PERENNIAL_CATALOGUE])
    causes = ("ombre", "froid", "secheresse", "sénescence", "herbivorie", "fin_de_cycle",
              "maladie", "grele", "gel", "vent", "asphyxie", "usure", JOUEUR, AUTOMATE)
    vivantes, mortes = cles[:12], cles[12:]
    registre = []
    for i, e in enumerate(mortes):
        an = 3 + i * 157 // len(mortes)
        mort = {"espece": e, "quoi": "disparition", "cause": causes[i % len(causes)],
                "age_ans": 80.5 + i if e in ARBRES else 0.4, "tuile": "NO"}
        registre += [{"semaine": 52 * an - 40, **mort},
                     {"semaine": 52 * an - 30, "espece": e, "quoi": "retour"},
                     {"semaine": 52 * an - 5, **mort}]
    for e in vivantes[:6]:
        for s in range(100, 8000, 200):
            registre += [{"semaine": s, "espece": e, "quoi": "disparition",
                          "cause": "froid", "age_ans": 0.4, "tuile": "S"},
                         {"semaine": s + 9, "espece": e, "quoi": "retour"}]
    registre.sort(key=lambda r: r["semaine"])

    def bilan(an):
        return {"an": an, "vivants": {e: 100 + 7 * i for i, e in enumerate(vivantes)},
                "morts": {e: {c: 1 + an % 3 for c in causes} for e in cles},
                "morts_jeunes": {e: {c: 1 for c in causes} for e in cles},
                "levees": {e: 12 for e in cles}, "autres": {}, "marquante": True}
    return {"annees": [bilan(a) for a in range(1, 161)], "registre": registre,
            "en_cours": {**bilan(161), "semaine": 8330}}


def test_resume():
    brut = _brut_160_ans()
    lancement = {"commit": "1bdc3c23", "date": "2026-12-30 11:05"}
    texte = resumer(brut, lancement)
    octets = len(texte.encode("utf-8"))
    print(f"  résumé fabriqué : {octets} octets")
    check("160 ans sous 5 Ko", octets <= 5000, octets)
    lignes = texte.splitlines()
    check("l'en-tête dit la version", "1bdc3c23" in lignes[0] and "2026-12-30 11:05" in lignes[0],
          lignes[0])
    dizaines = [l for l in lignes if " / 12 / " in l and l.startswith("  ")]
    check("première année, tous les dix ans, année en cours", len(dizaines) == 18
          and dizaines[0].startswith("  1 : ")
          and dizaines[-1].startswith("  161 (en cours) : "), dizaines)
    n = len(PLANT_CATALOGUE) + len(PERENNIAL_CATALOGUE) - 12
    check("éteintes : la dernière disparition seule", f"éteintes à ce jour : {n} " in texte, n)
    check("éclipses comptées, pas listées", texte.count("Achillée millefeuille 40") == 1, texte)
    morts = sum(k for b in [*brut["annees"], brut["en_cours"]]
                for cs in b["morts"].values() for k in cs.values())
    check("toutes les morts, année en cours comprise",
          f"toutes années : {morts}, dont" in texte, morts)
    check("thym et framboisier ne sont pas des arbres",
          "noyer" in ARBRES and not ARBRES & {"thym", "framboisier", "lierre"}, ARBRES)
    check("refait à l'identique depuis le JSON",
          resumer(json.loads(json.dumps(brut)), lancement) == texte)
    vide = Chronique().brut()
    check("partie pas commencée : pas d'erreur", "aucune semaine" in resumer(vide, lancement))


def test_qui_a_tue():
    """Deux vrais `deraciner`, par la façade que l'automate et le joueur partagent."""
    from sim import actions as A
    from tools.simserver.server import SimServer
    srv = SimServer()
    srv.cmd_init({"config": "smoke", "seed": 42, "vigueur_infinie": True})
    assert srv.cmd_step_week({}).get("ok")
    gs = srv.engine.game_state

    def arracher(_engine=None):
        tuile = gs["tiles"][0]
        cible = next(p for p in tuile.plants if p.is_alive)
        assert A.deraciner(gs, gs["current_player"], cible, gs["eco"][tuile.tile_id])

    def compte(cause):
        brut = srv.cmd_perf_report({})["chronique"]["brut"]
        return sum(cs.get(cause, 0) for b in [*brut["annees"], brut["en_cours"]]
                   for cs in b["morts"].values())

    srv._automate = NS(jouer_tick=arracher, cueillies=())   # seul le geste compte ici
    srv.automate_block = lambda gs: {}
    assert srv.cmd_step_week({}).get("ok")
    srv._automate = None
    check("arraché par l'automate : `automate`, dit dans la semaine même",
          (compte(AUTOMATE), compte(JOUEUR)) == (1, 0), (compte(AUTOMATE), compte(JOUEUR)))
    arracher()
    assert srv.cmd_step_week({}).get("ok")
    check("arraché par le joueur : `joueur`",
          (compte(AUTOMATE), compte(JOUEUR)) == (1, 1), (compte(AUTOMATE), compte(JOUEUR)))


def test_version():
    from tools.simserver.server import SimServer
    commit = "0123456789abcdef0123456789abcdef01234567"
    with tempfile.TemporaryDirectory() as d:
        racine = Path(d)
        check("hors dépôt : « inconnu », sans erreur", commit_court(racine) == INCONNU)
        git = racine / ".git"
        (git / "refs/heads").mkdir(parents=True)
        (git / "HEAD").write_text("ref: refs/heads/main\n")
        check("branche sans commit : « inconnu »", commit_court(racine) == INCONNU)
        (git / "packed-refs").write_text(f"# pack-refs\n{commit} refs/heads/main\n")
        check("branche rangée dans `packed-refs`", commit_court(racine) == commit[:8])
        (git / "refs/heads/main").write_text("f" * 40 + "\n")
        check("le fichier de la branche passe avant", commit_court(racine) == "f" * 8)
        (git / "HEAD").write_text(commit + "\n")
        check("commit détaché", commit_court(racine) == commit[:8])
        copie, renvoi = racine / "copie", git / "worktrees/copie"
        copie.mkdir()
        renvoi.mkdir(parents=True)
        (copie / ".git").write_text(f"gitdir: {renvoi}\n")
        (renvoi / "HEAD").write_text("ref: refs/heads/main\n")
        (renvoi / "commondir").write_text("../..\n")
        check("copie de travail", commit_court(copie) == "f" * 8)
        (git / "HEAD").write_text("n'importe quoi")
        check("contenu inattendu : « inconnu »", commit_court(racine) == INCONNU)
    srv = SimServer()
    init = srv.cmd_init({"config": "smoke", "seed": 42})
    check("`init` et le rapport disent la même version",
          init["lancement"] == LANCEMENT == srv.cmd_perf_report({})["lancement"], LANCEMENT)
    entier, court = srv.cmd_perf_report({}), srv.cmd_perf_report({"sans_chronique": True})
    check("`sans_chronique` n'ôte que la partie",
          set(entier) - set(court) == {"chronique", "sous_sol"} and set(court) <= set(entier),
          set(entier) ^ set(court))


if __name__ == "__main__":
    test_logique()
    test_froid_sans_entete()
    test_serveur()
    test_resume()
    test_qui_a_tue()
    test_version()
    print("ÉCHECS :", ECHECS if ECHECS else "aucun")
    raise SystemExit(1 if ECHECS else 0)
