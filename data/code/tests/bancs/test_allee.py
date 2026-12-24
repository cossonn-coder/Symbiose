"""
SYMBIOSE — tests/bancs/test_allee.py
Oracle du banc `allee` (sous-sol commun ⑤), joué PAR LE PONT comme le fera le testeur :
EX-5, le pommier du bord profite de la terre soignée de l'autre côté de l'allée ;
EX-6, personne ne puise sous la maison, et un pot garde ses racines.

L'apport : les deux rangs de parcelles qui bordent l'allée, en face du pommier, reçoivent
à parts égales tout le bac de la tuile SOIGNEE. Trente semaines, la même partie avec et
sans, `nourriture.n` moyennée sur la durée : la terre pauvre se refait en une saison, la
dernière semaine seule ne montrerait plus que le reste de l'écart.

Lancement (depuis data/code/) :  python3 -m tests.bancs.test_allee [graine …]   (42 seule
par défaut ; les trois graines d'EX-5 : 42 7 2026)
"""
import sys

from bancs import sous_sol as B
from constants import PLOT_CM
from tests.simserver.harness import ServerProc

SEUIL_EX5 = 0.05
ECART_POT = 0.001
RANG, COL_POT = B.RANG_ARBRES, B.POT_RC[1]
EN_FACE = [(r, c) for r in range(RANG - 2, RANG + 3) for c in (0, 1)]
AUTOUR_DU_POT = [(r, c) for r in range(B.POT_RC[0] - 1, B.RANGS)
                 for c in range(COL_POT - 1, COL_POT + 2)]
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'OK ' if cond else 'XX '} {name}" + (f" — {detail}" if detail else ""))


def jouer(graine, semaines, tuile=None, parcelles=()):
    """Une partie du banc par le pont : le bac de `tuile` épandu à parts égales sur
    `parcelles` avant la première semaine. Rend (monde, snapshots)."""
    s = ServerProc()
    rep = s.send(cmd="init", config="allee", seed=graine, sous_sol=True)
    assert rep["ok"], rep
    for r, c in parcelles:
        fait = s.send(cmd="action", verb="epandre",
                      target={"tile": tuile, "r": r, "c": c, "structure": 0},
                      params={"q": B.COMPOST / len(parcelles)})["result"]
        assert fait["applied"], fait
    snaps = [s.send(cmd="step_week")["snapshot"] for _ in range(semaines)]
    s.send(cmd="quit")
    s.close()
    return rep["world"], snaps


def pied(snap, tuile, plot):
    """La plante posée par le banc au centre de cette parcelle."""
    y, x = ((v + 0.5) * PLOT_CM for v in plot)
    return next(p for p in snap["plants"]
                if (p["tile"], p["x_cm"], p["y_cm"]) == (tuile, x, y))


def azote(snaps, plot):
    parts = [pied(s, B.PAUVRE, plot)["nourriture"]["n"] for s in snaps]
    return sum(parts) / len(parts)


def test_allee(graine):
    print(f"\n[EX-5] graine {graine}, 30 semaines")
    _, sans = jouer(graine, 30)
    _, avec = jouer(graine, 30, B.SOIGNEE, EN_FACE)
    gain = {nom: azote(avec, plot) / azote(sans, plot) - 1.0
            for nom, plot in (("bord", B.POMMIER), ("témoin", B.TEMOIN))}
    parts = pied(sans[9], B.PAUVRE, B.POMMIER)["nourriture"]
    check("c'est l'azote qui manque au pommier", parts["n"] == min(parts.values()), parts)
    check("au moins 5 % d'azote de plus avec l'apport d'en face", gain["bord"] >= SEUIL_EX5,
          f"{gain['bord']:+.1%} en moyenne ; première semaine, dixième, dernière : "
          + ", ".join(f"{azote(avec[w:w + 1], B.POMMIER) / azote(sans[w:w + 1], B.POMMIER) - 1:+.1%}"
                      for w in (0, 9, 29)))
    check("rien pour le témoin, trop loin", abs(gain["témoin"]) < 0.001,
          f"{gain['témoin']:+.2%}")
    return sans


def test_maison_et_pot(graine, sans):
    """`sans` : la partie sans apport, déjà jouée ; ses dix premières semaines servent."""
    print(f"\n[EX-6] graine {graine}, 10 semaines")
    sans = sans[:10]
    monde, avec = jouer(graine, 10, B.PAUVRE, AUTOUR_DU_POT)
    x0, y0, x1, y1 = (v // PLOT_CM for v in monde["house"]["footprint_cm"])
    au_mur = [pied(s, tuile, plot) for s in sans
              for tuile, plot in ((B.PAUVRE, B.CONSOUDE), (B.SOIGNEE, B.FIGUIER))]
    check("consoude et figuier vivants, racines jusqu'au pied du mur",
          not any(p["dead"] for p in au_mur)
          and all(any(ligne == y1 for ligne, _ in p["parcelles"]) for p in au_mur))
    sous = [q for s in sans + avec for p in s["plants"] if not p["dead"]
            for q in p["parcelles"] if y0 <= q[0] < y1 and x0 <= q[1] < x1]
    check("aucune parcelle sous la maison", not sous, sous[:3])
    pots = [[s["containers"][0]["plants"][0]["nourriture"] for s in snaps]
            for snaps in (sans, avec)]
    ecart = max(abs(a[nut] - b[nut]) for a, b in zip(*pots) for nut in "npk")
    check("enrichir la terre autour du pot ne lui donne rien", ecart < ECART_POT,
          f"écart {ecart:.4f} ; azote de sa terre : {pots[0][0]['n']} puis {pots[0][9]['n']}")


def test_racines_au_mur():
    """La vérification d'EX-6 n'aurait pas de sens si ces plantes n'atteignaient pas la
    maison : sans elle, elles y auraient des racines."""
    print("\n[mise en scène] les racines iraient sous la maison")
    tuiles = {t.tile_id: t for t in B.allee()[0]}
    for tuile, plot in ((B.PAUVRE, B.CONSOUDE), (B.SOIGNEE, B.FIGUIER)):
        p = next(p for p in tuiles[tuile].plants if p.position == plot)
        n = sum(r < 0 for r, _ in p.root_plots)
        check(p.name, n > 0, f"{n} parcelles sur {len(p.root_plots)}")


def main(graines):
    test_racines_au_mur()
    for graine in graines:
        test_maison_et_pot(graine, test_allee(graine))
    n_ok = sum(ok for _, ok in _results)
    print(f"\n[test_allee] {n_ok}/{len(_results)} OK")
    sys.exit(0 if n_ok == len(_results) else 1)


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]] or [42])
