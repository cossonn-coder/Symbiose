"""
SYMBIOSE — tests/test_corps.py
Test ciblé du CORPS du jardinier (sprint ÉCONOMIE DE LA VIGUEUR ①, D192 §3).

  1. Opt-in : sans corps, recharge d'avant ; le serveur de jeu en donne un.
  2. Forme : monte à l'effort régulier, descend lentement, remonte plus vite sous le record.
  3. Recharge : entre 10 et 30 × maîtrise, plus forte après une semaine calme.
  4. Effort : la Vigueur réellement débitée par un travail — ni achat, ni poison, ni
     automate, ni « Vigueur infinie ».
  5. Début de saison : le plein remplace la recharge, le corps avance quand même.
  6. Calibrage : les critères du banc (`tools/banc_vigueur.py`, tronçon ③) restent tenus.

Lancement (depuis data/code) :  python3 -m tests.test_corps
"""
import contextlib
import sys

from fields.fongique import REGISTRE_FONGIQUE, COMESTIBLE, VENENEUX, MORTEL
from sim import actions as A
from sim import catalogue, champignon_manger as CM, corps as C, magazine, maitrise, outils
from sim import nourriture as N, vigueur as V
from sim.engine.calendrier import est_debut_saison
from sim.seeds import PlayerSeedBank
from tools import banc_vigueur as B
from tools.jardinier_auto import BRIDE, LIBRE, JardinierAutomate, marquer_jardin_cultive
from tools.simserver.server import SimServer

J = "joueur_1"
VIGUEUR = 300.0     # de quoi payer le plus cher des achats (120)
_results: list[tuple[str, bool]] = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {name}" + (f" — {detail}" if detail else ""))


def proche(a, b):
    return abs(a - b) < 1e-9


def _joueur(courante=100.0):
    gs = {}
    V.ensure_player(gs, J)["courante"] = courante
    return gs, V.ensure_corps(gs, J)


def _semaine(corps, effort):
    corps["effort"] = effort
    return C.avancer_semaine(corps)


def _serveur(config="full", **msg):
    srv = SimServer()
    with contextlib.redirect_stdout(sys.stderr):
        assert srv.cmd_init({"config": config, "seed": 42, **msg}).get("ok")
    return srv, srv.engine.game_state


def test_opt_in():
    print("\n[1] opt-in")
    gs = {}
    st = V.ensure_player(gs, J)
    V.spend(gs, J, 40.0)
    V.tick_player_vigueur(gs)
    check("sans corps : rien n'est créé, recharge = REGEN_BASE",
          "corps" not in st and st["courante"] == 60.0 + V.REGEN_BASE)
    c = V.ensure_corps(gs, J)
    check("départ sans effort ni forme, ventre vide",
          c == {"effort": 0.0, "effort_avant": 0.0, "forme": 0.0, "forme_record": 0.0, "faim": 1.0})
    c["forme"] = 0.4
    check("ensure_corps rend le corps existant", V.ensure_corps(gs, J)["forme"] == 0.4)
    for config in ("smoke", "full"):
        _, monde = _serveur(config)
        check(f"le serveur donne un corps ({config})", "corps" in monde["vigueur"][J])


def test_forme():
    print("\n[2] forme")
    c = C.nouveau()
    _semaine(c, 1000.0)
    check("un gros effort isolé ne fait qu'un pas", proche(c["forme"], C.PAS_GAIN))
    vues = [c["forme"]]
    for _ in range(20):
        _semaine(c, C.EFFORT_PLEIN)
        vues.append(c["forme"])
    check("l'effort régulier la fait monter, jamais au-delà de 1",
          vues == sorted(vues) and 0.9 < vues[-1] < 1.0, f"{vues[-1]:.3f}")
    haut = c["forme"]
    _semaine(c, 0.0)
    check("à l'arrêt elle perd un petit pas", proche(c["forme"], haut * (1 - C.PAS_PERTE)))
    for _ in range(200):
        _semaine(c, 0.0)
    check("longue pause : forme → 0 sans passer dessous, record gardé",
          0.0 <= c["forme"] < 0.01 and c["forme_record"] == haut)

    neuf, ancien = C.nouveau(), {**C.nouveau(), "forme_record": 0.6}
    for _ in range(3):
        _semaine(neuf, C.EFFORT_PLEIN)
        _semaine(ancien, C.EFFORT_PLEIN)
    check("sous le record, on remonte plus vite que la première fois",
          ancien["forme"] > neuf["forme"], f"{ancien['forme']:.3f} > {neuf['forme']:.3f}")

    c = {**C.nouveau(), "forme": 0.5, "forme_record": 0.6}
    _semaine(c, C.EFFORT_PLEIN)
    check("la montée rapide s'arrête au record", c["forme"] == c["forme_record"] == 0.6)
    _semaine(c, C.EFFORT_PLEIN)
    check("puis reprend au pas normal", proche(c["forme"], 0.6 + C.PAS_GAIN * 0.4))
    c = {**C.nouveau(), "forme": 0.599, "forme_record": 0.6}
    _semaine(c, C.EFFORT_PLEIN)
    check("au ras du record, jamais plus lent que la première fois",
          proche(c["forme"], 0.599 + C.PAS_GAIN * 0.401))


def test_recharge():
    print("\n[3] recharge")
    for maitrise_acquise in (False, True):
        gs, c = _joueur()
        if maitrise_acquise:
            maitrise.decouvrir(gs, J, "tomate")
            gs["maitrise"][J]["objets"]["tomate"]["palier"] = 5
        bonus = V.palier_bonus(gs, J)
        recharges = []
        for i in range(120):
            V.ensure_player(gs, J)["courante"] = 0.0
            c["effort"] = (0.0, 5.0, 14.0, 15.0, 30.0, 500.0)[i * 7 % 6] if i < 60 else 30.0 * (i % 2)
            V.tick_player_vigueur(gs)
            recharges.append(V.ensure_player(gs, J)["courante"])
        check(f"toujours entre 10 et 30 × maîtrise (bonus {bonus:.3f})",
              min(recharges) >= 10.0 * bonus - 1e-9 and max(recharges) <= 30.0 * bonus + 1e-9,
              f"{min(recharges):.1f} à {max(recharges):.1f}")
        check("le bonus attendu est bien actif", (bonus > 1.0) == maitrise_acquise)
    check("semaine calme, corps neuf : 10 de repos", proche(_semaine(C.nouveau(), 0.0), 10.0))
    check("semaine à demi calme : 5 de repos en moins",
          proche(_semaine({**C.nouveau(), "forme": 0.25}, 7.5), 10.0 * 0.25 + 5.0))
    gs, _ = _joueur(courante=95.0)
    V.tick_player_vigueur(gs)
    check("plafonnée au maximum", V.ensure_player(gs, J)["courante"] == 100.0)
    c = {**C.nouveau(), "faim": 0.0}
    _semaine(c, 0.0)
    faim = c["faim"]
    _semaine(c, 0.0)
    check("la faim revient, bornée à 1", proche(faim, C.FAIM_SEMAINE) and c["faim"] == 1.0)


def test_effort():
    print("\n[4] ce qui compte comme effort")
    gs, c = _joueur()
    V.spend(gs, J, 12.0)
    check("un geste compte pour sa Vigueur", c["effort"] == 12.0)
    V.spend(gs, J, 500.0)
    check("payé en partie : seule la Vigueur débitée compte", c["effort"] == 100.0)
    gs, c = _joueur()
    gs["options"] = {J: {"vigueur_infinie": True}}
    V.spend(gs, J, 12.0)
    check("« Vigueur infinie » : rien débité, rien noté", c["effort"] == 0.0)

    _, gs = _serveur()
    st, c = V.ensure_player(gs, J), V.ensure_corps(gs, J)

    def sans_effort(nom, faire):
        """`faire` débite de la Vigueur (vérifié) sans rien ajouter à l'effort."""
        st["courante"], c["effort"] = VIGUEUR, 0.0
        faire()
        check(f"{nom} : débité, pas d'effort", st["courante"] < VIGUEUR and c["effort"] == 0.0,
              f"reste {st['courante']:.1f}")

    sans_effort("commande au catalogue",
                lambda: catalogue.commander(gs, J, catalogue.offre_objets(gs, J)[0]["objet"]))
    sans_effort("botte de paille", lambda: outils.acquerir_materiau(gs, J, "botte_paille"))
    sans_effort("outil", lambda: outils.acquerir_outil(gs, J, outils.offre_outils(gs, J)[0]))

    def magazine_achat():
        gs.setdefault("player_seed_bank", PlayerSeedBank())
        offres, magazine.magazine_offres = magazine.magazine_offres, lambda *a: ["tomate"]
        try:
            assert magazine.acheter_au_magazine(gs, J, "tomate")
        finally:
            magazine.magazine_offres = offres
    sans_effort("graine du magazine", magazine_achat)

    tile = gs["tiles"][0]
    plante = next(p for t in gs["tiles"] for p in t.plants if p.is_alive)
    plante.genes["appetence_feuille"] = -1.0
    sans_effort("feuille toxique",
                lambda: A.manger(gs, J, plante, next(iter(gs["eco"].values()))))
    for tag in (VENENEUX, MORTEL):
        esp = next(k for k, v in REGISTRE_FONGIQUE.items()
                   if tag in v.comestibilite and COMESTIBLE not in v.comestibilite)

        def champignon():
            CM.pousser_debug(gs, tile.tile_id, 0, 0, esp)
            k = next(k for k in CM.carpophores_tuile(gs, tile) if k.espece == esp)
            assert CM.manger_carpophore(gs, J, tile, k.row, k.col, k.slot)["applied"]
        sans_effort(f"champignon {tag}", champignon)


def test_automate():
    print("\n[4 bis] l'automate n'entraîne pas le joueur")
    note, travaux = C.noter_effort, []

    def espion(corps, vigueur_debitee):
        travaux.append(vigueur_debitee)
        note(corps, vigueur_debitee)
    C.noter_effort = espion        # prouve que l'automate a vraiment travaillé
    try:
        for nom, profil in (("libre", LIBRE), ("payé", BRIDE)):
            srv, gs = _serveur()
            marquer_jardin_cultive(srv.engine, J)
            automate, c = JardinierAutomate(profil), V.ensure_corps(gs, J)
            travaux.clear()
            intact, rendue = True, True
            for _ in range(6):
                with contextlib.redirect_stdout(sys.stderr):
                    srv.engine.tick_semaine()
                c["effort"] = 7.0      # travail du joueur avant le passage de l'automate
                st = V.ensure_player(gs, J)
                st["courante"] = 42.0
                automate.jouer_tick(srv.engine)
                intact &= c["effort"] == 7.0
                rendue &= st["courante"] == 42.0
            check(f"profil {nom} : il a travaillé, l'effort du joueur est intact",
                  sum(travaux) > 0.0 and intact, f"{sum(travaux):.0f} de Vigueur")
            check(f"profil {nom} : la Vigueur du joueur est "
                  + ("dépensée" if profil.paie_vigueur else "intacte"),
                  rendue != profil.paie_vigueur)
    finally:
        C.noter_effort = note


def test_debut_saison():
    print("\n[5] début de saison")
    gs, c = _joueur(courante=3.0)
    c.update(effort=30.0, faim=0.1)
    V.refill_saison(gs)
    check("plein, et le corps a vécu sa semaine",
          V.ensure_player(gs, J)["courante"] == 100.0 and c["effort"] == 0.0
          and proche(c["forme"], C.PAS_GAIN) and proche(c["faim"], 0.7), f"{c}")
    srv, gs = _serveur("smoke")
    c, st = V.ensure_corps(gs, J), V.ensure_player(gs, J)
    ok = {True: [], False: []}
    for _ in range(14):
        debut = est_debut_saison((srv.engine.week - 1) % 52 + 1)
        st["courante"], c["effort"] = 0.0, 30.0
        with contextlib.redirect_stdout(sys.stderr):
            srv.engine.tick_semaine()
        plein = st["courante"] == V.vigueur_max(gs, J)
        ok[debut].append(plein == debut and c["effort"] == 0.0 and c["forme"] > 0.0)
    check("par la boucle : plein aux débuts de saison, recharge sinon, corps toujours avancé",
          ok[True] and ok[False] and all(ok[True] + ok[False]),
          f"{len(ok[True])} début(s), {len(ok[False])} semaine(s) ordinaires")


def test_calibrage():
    print("\n[6] calibrage (banc ③)")
    seul = {nom: B.simuler(profil) for nom, profil in B.PROFILS.items()}
    nourri = {nom: B.simuler(profil, B.TOUT) for nom, profil in B.PROFILS.items()}
    for nom in ("acharné", "alterné"):
        check(f"{nom}, sans manger : dépense plus qu'avant le sprint, chaque année",
              min(seul[nom].depense) > B.DEPENSE_AVANT,
              f"{min(seul[nom].depense):.0f} > {B.DEPENSE_AVANT:.0f}")
    for repas, bilans in (("sans manger", seul), ("à sa faim", nourri)):
        rapport = sum(bilans["alterné"].depense) / sum(bilans["acharné"].depense)
        check(f"souffler ne coûte presque rien ({repas})", rapport >= 0.9, f"{rapport:.2f}")
    semaine, hiver = B.perte_de_forme(1), B.perte_de_forme(13)
    check("une semaine de repos : moins de 10 % de la forme", semaine < 0.10, f"{semaine:.3f}")
    check("un hiver calme : plus de la moitié", hiver > 0.50, f"{hiver:.2f}")
    premiere, retour = B.montees(nourri["saisonnier"].formes)
    check("la forme se regagne en moitié moins de temps, à ± 25 %",
          0.375 <= retour / premiere <= 0.625, f"{retour} semaines contre {premiere}")
    part = sum(nourri["régulier"].mange) / sum(nourri["régulier"].depense)
    check("manger à sa faim : entre le quart et la moitié de la dépense d'un régulier",
          0.25 <= part <= 0.50, f"{part:.2f}")
    # Le nombre de fruits se simplifie : l'arbre entier suit le fruit. Valeur de FICHE
    # (plante éclatante) ; le rendement en jeu est plus bas (`00_etat.md`, tronçon ③).
    check("fiche : cueillir un fruit coûte moins que ce qu'il nourrit",
          all(f.effort < f.nourrit for f in N.FICHES.values()))


def main() -> int:
    print("=== test_corps ===")
    test_opt_in()
    test_forme()
    test_recharge()
    test_effort()
    test_automate()
    test_debut_saison()
    test_calibrage()
    rates = [n for n, ok in _results if not ok]
    print(f"\n{len(_results) - len(rates)}/{len(_results)} ok")
    return 1 if rates else 0


if __name__ == "__main__":
    sys.exit(main())
